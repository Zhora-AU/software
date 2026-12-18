// ═══════════════════════════════════════════════════════════════════════════
// task 8-13 — логика дашборда: клики, fetch, загрузка/ошибка, очистка
// ═══════════════════════════════════════════════════════════════════════════
"use strict";

// ── Ссылки на элементы страницы ──────────────────────────────────────────────
const resultArea = document.getElementById("result-area");
const actionButtons = document.querySelectorAll(".action-btn");
const clearButton = document.getElementById("clear-btn");
const catButton = document.getElementById("cat-btn");
const catDialog = document.getElementById("cat-dialog");
const catSteps = catDialog.querySelectorAll(".dialog-step");

// Последний созданный blob-URL картинки — его нужно освобождать
let currentChartUrl = null;

// ── Вспомогательные функции ──────────────────────────────────────────────────
// Освобождаем память браузера, занятую прошлым изображением
function revokeChartUrl() {
  if (currentChartUrl !== null) {
    URL.revokeObjectURL(currentChartUrl);
    currentChartUrl = null;
  }
}

// Экранируем текст перед вставкой в innerHTML
function escapeHtml(text) {
  const replacements = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  };
  return String(text).replace(/[&<>"']/g, (char) => replacements[char]);
}

// Показываем состояние «Загрузка...»
function showLoading(message) {
  revokeChartUrl();
  resultArea.setAttribute("aria-busy", "true");
  resultArea.innerHTML = `
    <div class="loading" role="status">
      <span class="spinner" aria-hidden="true"></span>
      <span>${escapeHtml(message)}</span>
    </div>`;
}

// Показываем ошибку красным блоком
function showError(message) {
  revokeChartUrl();
  resultArea.setAttribute("aria-busy", "false");
  resultArea.innerHTML = `
    <div class="error-box" role="alert">
      <strong>Ошибка</strong>
      <p>${escapeHtml(message)}</p>
    </div>`;
}

// Достаём текст ошибки из JSON-ответа сервера (или возвращаем код статуса)
async function readError(response) {
  try {
    const data = await response.json();
    return data.error || `Сервер ответил ${response.status}`;
  } catch (error) {
    return `Сервер ответил ${response.status}`;
  }
}

// ── Запрос статистики ────────────────────────────────────────────────────────
async function loadStat(metric) {
  showLoading("Считаю статистику...");
  try {
    const response = await fetch(`/api/stat/${encodeURIComponent(metric)}`, {
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(await readError(response));
    }

    const data = await response.json();
    resultArea.setAttribute("aria-busy", "false");
    resultArea.innerHTML = `
      <div class="stat-card">
        <div class="stat-label">${escapeHtml(data.label)}</div>
        <div class="stat-value">${escapeHtml(data.value)}</div>
        <div class="stat-note">таблица prices · база student_task</div>
      </div>`;
  } catch (error) {
    showError(`Не удалось загрузить статистику: ${error.message}`);
  }
}

// ── Запрос графика ───────────────────────────────────────────────────────────
async function loadChart(kind) {
  showLoading("Строю график...");
  try {
    const response = await fetch(`/api/chart/${encodeURIComponent(kind)}`, {
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(await readError(response));
    }

    // Сервер возвращает PNG — читаем его как двоичные данные (Blob)
    const blob = await response.blob();
    const imageUrl = URL.createObjectURL(blob);
    currentChartUrl = imageUrl;

    const title =
      kind === "histogram"
        ? "Распределение цен"
        : "Средняя цена по категориям";

    resultArea.setAttribute("aria-busy", "false");
    resultArea.innerHTML = `
      <figure class="chart-container">
        <img src="${imageUrl}" alt="${escapeHtml(title)}">
        <figcaption>${escapeHtml(title)}</figcaption>
      </figure>`;
  } catch (error) {
    showError(`Не удалось построить график: ${error.message}`);
  }
}

// ── Кнопка «Очистить» ────────────────────────────────────────────────────────
function clearResult() {
  revokeChartUrl();
  resultArea.setAttribute("aria-busy", "false");
  resultArea.innerHTML =
    '<p class="placeholder">← Нажмите кнопку слева, чтобы увидеть результат</p>';
}

// ── Шуточное сообщение от котика ─────────────────────────────────────────────
// Показываем только один шаг диалога: ask, beg или happy
function showCatStep(stepName) {
  catSteps.forEach((step) => {
    step.hidden = step.dataset.step !== stepName;
  });
}

// Открываем диалог всегда с первого шага
function openCatDialog() {
  showCatStep("ask");
  if (!catDialog.open) {
    catDialog.showModal();
  }
}

// ── Обработчики кликов ───────────────────────────────────────────────────────
// Клик по котику открывает шуточное сообщение
catButton.addEventListener("click", openCatDialog);

// Кнопки внутри диалога и клик по затемнённому фону
catDialog.addEventListener("click", (event) => {
  // Клик мимо карточки (по фону) закрывает окно
  if (event.target === catDialog) {
    catDialog.close();
    return;
  }

  // Ищем ближайшую кнопку с атрибутом data-cat-choice
  const button = event.target.closest("[data-cat-choice]");
  if (!button) {
    return;
  }

  const choice = button.dataset.catChoice;

  if (choice === "no") {
    showCatStep("beg"); // «Нет, пусть страдает!» → просьба о пощаде
  } else if (choice === "yes" || choice === "spare") {
    showCatStep("happy"); // согласие → радостный смайлик
  } else if (choice === "close") {
    catDialog.close();
  }
});

// Для всех кнопок, кроме «Очистить», читаем data-атрибуты
actionButtons.forEach((button) => {
  if (button.id === "clear-btn") {
    return;
  }

  button.addEventListener("click", () => {
    const action = button.dataset.action;

    if (action === "stat") {
      loadStat(button.dataset.metric);
    } else if (action === "chart") {
      loadChart(button.dataset.kind);
    }
  });
});

clearButton.addEventListener("click", clearResult);
