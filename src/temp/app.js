/**
 * Noor Al-Ilm — Live Frontend Client
 * Connects the UI directly to the FastAPI Islamic Agent System (/api/chat, /api/conversations).
 * Contains zero mock data: all conversations, responses, and cited sources come from live backend state.
 */

const I18N = {
  ar: {
    dir: 'rtl',
    lang: 'ar',
    brandName: 'نور العلم',
    brandSub: 'المساعد الإسلامي الذكي',
    heroTitle: 'اطرح سؤالك الشرعي أو الفكري بوضوح',
    heroSubtitle: 'إجابات موثقة من القرآن الكريم، القاعدة المعرفية، والمصادر العلمية المعتبرة.',
    langBtn: 'English',
    darkBtn: 'الوضع الليلي',
    lightBtn: 'الوضع النهاري',
    resetBtn: 'سؤال جديد',
    historyBtnLabel: 'المحادثات',
    historyTitle: 'المحادثات السابقة',
    newChatSide: 'محادثة جديدة',
    placeholder: 'اسأل في العقيدة، الفقه، القرآن الكريم، أو أرفق مستنداً لتبسيطه ومناقشته...',
    inputAria: 'اكتب سؤالك هنا',
    attachAria: 'إرفاق ملف نصي أو PDF',
    sendAria: 'إرسال السؤال',
    hint: 'يدعم البحث الدلالي في القرآن الكريم، مكتبة الكتب المعرفية، والمرفقات النصية (PDF و DOCX و TXT).',
    emptyHistory: 'لا توجد محادثات محفوظة بعد. ابدأ بأول سؤال لك.',
    emptyValidation: 'يرجى كتابة سؤالك أو إرفاق ملف قبل الإرسال.',
    fileTooLarge: 'حجم الملف يتجاوز الحد الأقصى (10 ميجابايت): ',
    maxFilesNotice: 'يمكن إرفاق 5 ملفات كحد أقصى في الرسالة الواحدة.',
    thinkingTitle: 'نور العلم يفكر...',
    thinkingSubtitle: 'جارٍ البحث في الأدلة والمصادر الموثقة وصياغة الإجابة',
    respTitle: 'نور العلم',
    respSubtitle: 'إجابة موثقة من النظام المعرفي',
    sourcesHeading: 'المصادر المسترجعة:',
    followupSimplifyLabel: 'بسّط لي أكثر',
    followupSimplifyPrompt: 'بسّط الإجابة السابقة أكثر بلغة أسهل ونقاط مختصرة.',
    followupPlanLabel: 'اعطني خطة عملية',
    followupPlanPrompt: 'اعطني خطة عملية وخطوات يومية واضحة لتطبيق ما سبق.',
    copyLabel: 'نسخ',
    copiedLabel: 'تم النسخ',
    deleteChatAria: 'حذف المحادثة',
    retryLabel: 'إعادة المحاولة',
    errorTitle: 'تعذر إتمام الطلب',
    networkError: 'تعذر الاتصال بالخادم. تأكد من تشغيل خدمة FastAPI ثم حاول مجدداً.',
    tafsirLabel: 'التفسير الميسر:',
    openSourceLink: 'فتح المصدر الأصلي',
    toolLabels: {
      quran_verse_lookup: 'القرآن الكريم',
      quran_semantic_search: 'بحث القرآن الدلالي',
      knowledge_rag_search: 'مكتبة الكتب المعرفية',
      web_search: 'بحث إسلام ويب',
      get_learner_profile: 'ملف المتعلم',
      update_learner_profile: 'حفظ ملف المتعلم',
    },
    timeNow: 'الآن',
    timeToday: 'اليوم',
    timeYesterday: 'أمس',
    msgCountSuffix: 'رسائل',
  },
  en: {
    dir: 'ltr',
    lang: 'en',
    brandName: 'Noor Al-Ilm',
    brandSub: 'Islamic Knowledge Agent',
    heroTitle: 'Ask your Islamic or philosophical question clearly',
    heroSubtitle: 'Evidence-based answers grounded in the Quran, indexed scholarly books, and verified sources.',
    langBtn: 'العربية',
    darkBtn: 'Dark Mode',
    lightBtn: 'Light Mode',
    resetBtn: 'New Question',
    historyBtnLabel: 'History',
    historyTitle: 'Previous Chats',
    newChatSide: 'New Chat',
    placeholder: 'Ask about creed, fiqh, the Quran, or attach a document to simplify and discuss...',
    inputAria: 'Type your question here',
    attachAria: 'Attach text document or PDF',
    sendAria: 'Send question',
    hint: 'Supports semantic Quran search, indexed knowledge-base books, and document attachments (PDF, DOCX, TXT).',
    emptyHistory: 'No saved conversations yet. Start by asking your first question.',
    emptyValidation: 'Please type your question or attach a file before sending.',
    fileTooLarge: 'File exceeds the 10 MB limit: ',
    maxFilesNotice: 'You can attach up to 5 files per message.',
    thinkingTitle: 'Noor Al-Ilm is researching...',
    thinkingSubtitle: 'Checking verified texts and formulating a structured answer',
    respTitle: 'Noor Al-Ilm',
    respSubtitle: 'Sourced response from your knowledge agent',
    sourcesHeading: 'Retrieved Sources:',
    followupSimplifyLabel: 'Simplify further',
    followupSimplifyPrompt: 'Please simplify the previous answer into shorter, clearer points.',
    followupPlanLabel: 'Give me a practical plan',
    followupPlanPrompt: 'Please turn the previous guidance into a clear, practical step-by-step plan.',
    copyLabel: 'Copy',
    copiedLabel: 'Copied',
    deleteChatAria: 'Delete conversation',
    retryLabel: 'Retry',
    errorTitle: 'Request failed',
    networkError: 'Could not reach the backend server. Ensure FastAPI is running and try again.',
    tafsirLabel: 'Tafsir al-Muyassar:',
    openSourceLink: 'Open source link',
    toolLabels: {
      quran_verse_lookup: 'Quran Lookup',
      quran_semantic_search: 'Quran Semantic Search',
      knowledge_rag_search: 'Knowledge RAG',
      web_search: 'Islamweb Search',
      get_learner_profile: 'Learner Profile',
      update_learner_profile: 'Saved Learner Profile',
    },
    timeNow: 'Just now',
    timeToday: 'Today',
    timeYesterday: 'Yesterday',
    msgCountSuffix: 'messages',
  },
};

const MAX_FILES = 5;
const MAX_FILE_BYTES = 10 * 1024 * 1024;
const PREF_THEME_KEY = 'noor-pref-theme';
const PREF_LANG_KEY = 'noor-pref-lang';
const PREF_USER_ID_KEY = 'noor-user-id';

function getOrCreateUserId() {
  let uid = localStorage.getItem(PREF_USER_ID_KEY);
  if (!uid) {
    uid =
      typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
        ? `learner-${crypto.randomUUID()}`
        : `learner-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem(PREF_USER_ID_KEY, uid);
  }
  return uid;
}

const state = {
  userId: getOrCreateUserId(),
  lang: localStorage.getItem(PREF_LANG_KEY) === 'en' ? 'en' : 'ar',
  isDark: localStorage.getItem(PREF_THEME_KEY) === 'dark',
  view: 'idle', // 'idle' | 'chat'
  isSending: false,
  conversations: [],
  activeConversationId: null,
  messages: [],
  pendingAttachments: [],
  lastFailedSubmission: null,
};

/* ---------- DOM References ---------- */
const htmlEl = document.documentElement;
const appRoot = document.getElementById('app-root');
const topHeader = document.getElementById('top-header');
const brandLink = document.getElementById('brand-link');
const brandName = document.getElementById('brand-name');
const brandSub = document.getElementById('brand-sub');
const heroTitle = document.getElementById('hero-title');
const heroSubtitle = document.getElementById('hero-subtitle');
const btnHistory = document.getElementById('btn-history');
const historyBtnLabel = document.getElementById('history-btn-label');
const btnReset = document.getElementById('btn-reset');
const resetLabel = document.getElementById('reset-label');
const btnTheme = document.getElementById('btn-theme');
const themeIcon = document.getElementById('theme-icon');
const themeLabel = document.getElementById('theme-label');
const btnLang = document.getElementById('btn-lang');
const langLabel = document.getElementById('lang-label');
const sidebarBackdrop = document.getElementById('sidebar-backdrop');
const historySidebar = document.getElementById('history-sidebar');
const historyTitle = document.getElementById('history-title');
const historyList = document.getElementById('history-list');
const btnCloseHistory = document.getElementById('btn-close-history');
const btnNewChatSide = document.getElementById('btn-new-chat-side');
const newChatSideLabel = document.getElementById('new-chat-side-label');
const chatStream = document.getElementById('chat-stream');
const chatDock = document.getElementById('chat-dock');
const chatForm = document.getElementById('chat-form');
const chatInput = document.getElementById('chat-input');
const fileInput = document.getElementById('file-input');
const btnAttach = document.getElementById('btn-attach');
const attachmentStrip = document.getElementById('attachment-strip');
const btnSend = document.getElementById('btn-send');
const sendIcon = document.getElementById('send-icon');
const formFeedback = document.getElementById('form-feedback');
const helperHint = document.getElementById('helper-hint');

/* ---------- Safe HTML & Lightweight Scholarly Markdown Renderer ---------- */

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function renderInlineMarkdown(escapedLine) {
  let out = escapedLine;
  // Safe links [label](https://...)
  out = out.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, (_m, label, url) => {
    return `<a href="${url}" target="_blank" rel="noopener noreferrer">${label}</a>`;
  });
  // Inline code
  out = out.replace(/`([^`]+)`/g, '<code>$1</code>');
  // Bold
  out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  // Italic
  out = out.replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, '$1<em>$2</em>');
  return out;
}

function renderMarkdown(rawText) {
  const safe = escapeHtml(rawText).replace(/\r\n/g, '\n');
  const lines = safe.split('\n');
  const html = [];
  let inUl = false;
  let inOl = false;
  let paragraphLines = [];

  function flushParagraph() {
    if (!paragraphLines.length) return;
    html.push(`<p>${paragraphLines.map(renderInlineMarkdown).join('<br>')}</p>`);
    paragraphLines = [];
  }

  function closeLists() {
    if (inUl) {
      html.push('</ul>');
      inUl = false;
    }
    if (inOl) {
      html.push('</ol>');
      inOl = false;
    }
  }

  for (const line of lines) {
    const trimmed = line.trim();

    if (!trimmed) {
      flushParagraph();
      closeLists();
      continue;
    }

    // Horizontal rule
    if (/^[-*_]{3,}$/.test(trimmed)) {
      flushParagraph();
      closeLists();
      html.push('<hr>');
      continue;
    }

    // Headings (# / ## / ### / ####)
    const headingMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (headingMatch) {
      flushParagraph();
      closeLists();
      const level = Math.min(4, Math.max(2, headingMatch[1].length + 1));
      html.push(`<h${level}>${renderInlineMarkdown(headingMatch[2])}</h${level}>`);
      continue;
    }

    // Blockquote
    const quoteMatch = trimmed.match(/^&gt;\s?(.*)$/);
    if (quoteMatch) {
      flushParagraph();
      closeLists();
      html.push(`<blockquote>${renderInlineMarkdown(quoteMatch[1])}</blockquote>`);
      continue;
    }

    // Unordered list
    const ulMatch = trimmed.match(/^[-*•]\s+(.+)$/);
    if (ulMatch) {
      flushParagraph();
      if (inOl) {
        html.push('</ol>');
        inOl = false;
      }
      if (!inUl) {
        html.push('<ul>');
        inUl = true;
      }
      html.push(`<li>${renderInlineMarkdown(ulMatch[1])}</li>`);
      continue;
    }

    // Ordered list (Latin or Arabic-Indic digits)
    const olMatch = trimmed.match(/^(?:[0-9]+|[٠-٩]+)[.)]\s+(.+)$/);
    if (olMatch) {
      flushParagraph();
      if (inUl) {
        html.push('</ul>');
        inUl = false;
      }
      if (!inOl) {
        html.push('<ol>');
        inOl = true;
      }
      html.push(`<li>${renderInlineMarkdown(olMatch[1])}</li>`);
      continue;
    }

    closeLists();
    paragraphLines.push(trimmed);
  }

  flushParagraph();
  closeLists();

  return html.join('');
}

/* ---------- Date & Formatting Helpers ---------- */

function formatRelativeTime(isoString) {
  const t = I18N[state.lang];
  if (!isoString) return '';
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return '';

  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMin = Math.floor(diffMs / 60000);
  if (diffMin < 2) return t.timeNow;

  const sameDay =
    date.getFullYear() === now.getFullYear() &&
    date.getMonth() === now.getMonth() &&
    date.getDate() === now.getDate();

  const locale = state.lang === 'ar' ? 'ar-EG' : 'en-US';
  if (sameDay) {
    return date.toLocaleTimeString(locale, { hour: '2-digit', minute: '2-digit' });
  }

  const yesterday = new Date(now);
  yesterday.setDate(now.getDate() - 1);
  const isYesterday =
    date.getFullYear() === yesterday.getFullYear() &&
    date.getMonth() === yesterday.getMonth() &&
    date.getDate() === yesterday.getDate();
  if (isYesterday) return t.timeYesterday;

  return date.toLocaleDateString(locale, { month: 'short', day: 'numeric' });
}

function readFileAsBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || '');
      const base64 = result.includes(',') ? result.split(',', 2)[1] : result;
      resolve(base64);
    };
    reader.onerror = () => reject(new Error('Failed to read file'));
    reader.readAsDataURL(file);
  });
}

function showFeedback(message, isError = false) {
  if (!message) {
    formFeedback.hidden = true;
    formFeedback.textContent = '';
    return;
  }
  formFeedback.hidden = false;
  formFeedback.textContent = message;
  formFeedback.className = isError
    ? 'text-center font-label text-label-sm mt-gutter-sm px-gutter-md text-light-error dark:text-dark-error'
    : 'text-center font-label text-label-sm mt-gutter-sm px-gutter-md text-light-on-surface-variant dark:text-dark-on-surface-variant';
}

function resizeTextarea() {
  chatInput.style.height = 'auto';
  const maxHeight = 168;
  const nextHeight = Math.min(chatInput.scrollHeight, maxHeight);
  chatInput.style.height = `${Math.max(32, nextHeight)}px`;
  chatInput.style.overflowY = chatInput.scrollHeight > maxHeight ? 'auto' : 'hidden';
}

function scrollToLatest() {
  window.requestAnimationFrame(() => {
    window.scrollTo({
      top: document.documentElement.scrollHeight,
      behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
    });
  });
}

/* ---------- View & Sidebar State ---------- */

function enterChatView(animate = true) {
  if (state.view === 'chat') return;
  state.view = 'chat';
  appRoot.setAttribute('data-view', 'chat');
  chatStream.hidden = false;
  btnReset.hidden = false;
  helperHint.hidden = true;
  chatDock.setAttribute('data-state', 'docked');

  if (animate) {
    chatDock.classList.remove('is-animating-down');
    void chatDock.offsetWidth;
    chatDock.classList.add('is-animating-down');
  }

  window.NoorScene3D?.setDocked(true);
}

function resetToIdleView() {
  if (state.isSending) return;
  state.view = 'idle';
  state.activeConversationId = null;
  state.messages = [];
  state.lastFailedSubmission = null;

  appRoot.setAttribute('data-view', 'idle');
  chatStream.hidden = true;
  chatStream.innerHTML = '';
  btnReset.hidden = true;
  helperHint.hidden = false;
  chatDock.classList.remove('is-animating-down');
  chatDock.setAttribute('data-state', 'center');
  showFeedback('');
  renderHistory();
  closeMobileSidebar();
  window.NoorScene3D?.setDocked(false);
  chatInput.focus();
}

function closeMobileSidebar() {
  if (window.innerWidth < 1024) {
    historySidebar.classList.add('hidden');
    historySidebar.classList.remove('flex');
    sidebarBackdrop.hidden = true;
    btnHistory.setAttribute('aria-expanded', 'false');
  }
}

function toggleSidebar() {
  if (window.innerWidth >= 1024) {
    const isCurrentlyVisible = !historySidebar.classList.contains('lg:hidden');
    historySidebar.classList.toggle('lg:hidden', isCurrentlyVisible);
    historySidebar.classList.toggle('lg:flex', !isCurrentlyVisible);
    appRoot.classList.toggle('sidebar-collapsed', isCurrentlyVisible);
    btnHistory.setAttribute('aria-expanded', String(!isCurrentlyVisible));
  } else {
    const isHidden = historySidebar.classList.contains('hidden');
    historySidebar.classList.toggle('hidden', !isHidden);
    historySidebar.classList.toggle('flex', isHidden);
    sidebarBackdrop.hidden = !isHidden;
    btnHistory.setAttribute('aria-expanded', String(isHidden));
  }
}

/* ---------- Renderers (Zero Mock Data) ---------- */

function renderAttachments() {
  if (!state.pendingAttachments.length) {
    attachmentStrip.hidden = true;
    attachmentStrip.innerHTML = '';
    return;
  }

  attachmentStrip.hidden = false;
  attachmentStrip.innerHTML = state.pendingAttachments
    .map((file, idx) => {
      const iconName = file.type && file.type.startsWith('image/') ? 'image' : 'description';
      const kb = Math.max(1, Math.round(file.size / 1024));
      return (
        '<span class="inline-flex items-center gap-gutter-xs px-gutter-sm py-1 rounded-full bg-light-surface-container-lowest dark:bg-dark-surface-container text-light-primary dark:text-dark-primary border border-light-outline-variant dark:border-dark-outline-variant shadow-sm font-label text-label-sm">' +
        `<span class="material-symbols-outlined text-base" aria-hidden="true">${iconName}</span>` +
        `<span class="max-w-[160px] truncate">${escapeHtml(file.name)}</span>` +
        `<span class="opacity-70 tabular-nums">${kb}KB</span>` +
        `<button type="button" data-remove-att="${idx}" aria-label="Remove ${escapeHtml(file.name)}" class="inline-flex items-center justify-center hover:text-light-error dark:hover:text-dark-error">` +
        '<span class="material-symbols-outlined text-sm" aria-hidden="true">close</span>' +
        '</button>' +
        '</span>'
      );
    })
    .join('');
}

function renderHistory() {
  const t = I18N[state.lang];

  if (!state.conversations.length) {
    historyList.innerHTML =
      '<div class="flex flex-col items-center justify-center text-center gap-gutter-xs py-8 px-gutter-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">' +
      '<span class="material-symbols-outlined text-2xl opacity-60" aria-hidden="true">chat_bubble_outline</span>' +
      `<p class="font-body text-label-sm leading-relaxed">${escapeHtml(t.emptyHistory)}</p>` +
      '</div>';
    return;
  }

  historyList.innerHTML = state.conversations
    .map((conv) => {
      const isActive = conv.id === state.activeConversationId;
      const activeClasses = isActive
        ? 'bg-light-surface-container dark:bg-dark-surface-container text-light-primary dark:text-dark-primary border-light-primary/30 dark:border-dark-primary/30'
        : 'bg-transparent text-light-on-surface dark:text-dark-on-surface border-transparent hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container';
      const timeText = formatRelativeTime(conv.updated_at);

      return (
        `<div class="group relative flex items-center rounded-md border transition-colors duration-state-change ease-state-change ${activeClasses}">` +
        `<button type="button" data-history-id="${escapeHtml(conv.id)}" class="flex-1 min-w-0 text-start flex items-start gap-gutter-sm p-gutter-sm rounded-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-primary dark:focus-visible:ring-dark-primary">` +
        '<span class="material-symbols-outlined text-light-primary dark:text-dark-primary shrink-0 mt-0.5 text-lg" aria-hidden="true">chat</span>' +
        '<div class="min-w-0 flex-1 flex flex-col">' +
        `<span class="font-label text-label-lg leading-snug line-clamp-2">${escapeHtml(conv.title)}</span>` +
        `<span class="font-label text-label-sm text-light-on-surface-variant dark:text-dark-on-surface-variant tabular-nums">${escapeHtml(timeText)}</span>` +
        '</div>' +
        '</button>' +
        `<button type="button" data-delete-id="${escapeHtml(conv.id)}" aria-label="${escapeHtml(t.deleteChatAria)}" title="${escapeHtml(t.deleteChatAria)}" class="shrink-0 opacity-0 group-hover:opacity-100 focus:opacity-100 me-1 inline-flex items-center justify-center w-7 h-7 rounded-full text-light-on-surface-variant dark:text-dark-on-surface-variant hover:text-light-error dark:hover:text-dark-error hover:bg-light-surface-container-highest dark:hover:bg-dark-surface-container-high transition-opacity duration-state-change">` +
        '<span class="material-symbols-outlined text-base" aria-hidden="true">delete</span>' +
        '</button>' +
        '</div>'
      );
    })
    .join('');
}

function buildUserMessageElement(msg) {
  const wrapper = document.createElement('div');
  wrapper.className = 'flex justify-start response-enter';

  const attachmentsHtml = (msg.attachments || []).length
    ? '<div class="flex flex-wrap gap-1.5 mt-2 pt-2 border-t border-white/20">' +
      msg.attachments
        .map(
          (att) =>
            '<span class="inline-flex items-center gap-1 text-label-sm opacity-90">' +
            '<span class="material-symbols-outlined text-sm" aria-hidden="true">attach_file</span>' +
            `<span>${escapeHtml(att.name)}</span>` +
            '</span>'
        )
        .join('') +
      '</div>'
    : '';

  wrapper.innerHTML =
    '<div class="max-w-xl px-gutter-lg py-gutter-md rounded-lg bg-light-primary dark:bg-dark-primary text-light-on-primary dark:text-dark-on-primary shadow-md">' +
    `<p class="font-body text-body-lg whitespace-pre-wrap break-words">${escapeHtml(msg.content)}</p>` +
    attachmentsHtml +
    '</div>';

  return wrapper;
}

function buildAssistantMessageElement(msg, isLatest) {
  const t = I18N[state.lang];
  const article = document.createElement('article');
  article.className =
    'response-enter w-full bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant rounded-lg p-gutter-md sm:p-gutter-lg shadow-3d-card flex flex-col gap-gutter-md';

  // Real tools used subtitle (only shows actual tools invoked by the agent)
  const toolNames = (msg.tools_used || [])
    .map((name) => t.toolLabels[name] || name)
    .filter(Boolean);
  const subtitleText = toolNames.length ? toolNames.join(' · ') : t.respSubtitle;

  // Real retrieved sources section (strictly omitted if no sources were returned by tools)
  const sources = Array.isArray(msg.sources) ? msg.sources : [];
  let sourcesHtml = '';
  if (sources.length > 0) {
    const chipsHtml = sources
      .map((src, idx) => {
        const icon =
          src.type === 'quran'
            ? 'menu_book'
            : src.type === 'book'
              ? 'auto_stories'
              : 'public';
        return (
          `<button type="button" data-source-index="${idx}" aria-expanded="false" class="source-chip inline-flex items-center gap-gutter-xs px-gutter-md py-1.5 rounded-full bg-light-surface-container-low dark:bg-dark-surface-container text-light-tertiary dark:text-dark-tertiary border border-light-outline-variant dark:border-dark-outline-variant hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-tertiary dark:focus-visible:ring-dark-tertiary transition-colors duration-state-change ease-state-change">` +
          `<span class="material-symbols-outlined text-base" aria-hidden="true">${icon}</span>` +
          `<span class="font-label text-label-sm">${escapeHtml(src.label || src.title)}</span>` +
          '</button>'
        );
      })
      .join('');

    sourcesHtml =
      '<div class="flex flex-col gap-gutter-sm pt-gutter-sm border-t border-light-outline-variant/60 dark:border-dark-outline-variant/60">' +
      `<span class="font-label text-label-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">${escapeHtml(t.sourcesHeading)}</span>` +
      `<div class="flex flex-wrap items-center gap-gutter-sm">${chipsHtml}</div>` +
      '<div class="source-detail-box" hidden></div>' +
      '</div>';
  }

  // Follow-up real agent action buttons on the latest assistant card
  const followupsHtml = isLatest
    ? '<footer class="flex flex-wrap items-center justify-between gap-gutter-sm pt-gutter-sm border-t border-light-outline-variant/70 dark:border-dark-outline-variant/70">' +
      '<div class="flex flex-wrap items-center gap-gutter-sm">' +
      `<button type="button" data-followup="simplify" class="inline-flex items-center gap-gutter-xs px-gutter-md py-1.5 rounded-full bg-light-surface-container-low dark:bg-dark-surface-container text-light-primary dark:text-dark-primary border border-light-outline-variant dark:border-dark-outline-variant hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-primary dark:focus-visible:ring-dark-primary transition-colors duration-state-change ease-state-change font-label text-label-lg">${escapeHtml(t.followupSimplifyLabel)}</button>` +
      `<button type="button" data-followup="plan" class="inline-flex items-center gap-gutter-xs px-gutter-md py-1.5 rounded-full bg-light-surface-container-low dark:bg-dark-surface-container text-light-primary dark:text-dark-primary border border-light-outline-variant dark:border-dark-outline-variant hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-primary dark:focus-visible:ring-dark-primary transition-colors duration-state-change ease-state-change font-label text-label-lg">${escapeHtml(t.followupPlanLabel)}</button>` +
      '</div>' +
      '</footer>'
    : '';

  article.innerHTML =
    '<header class="flex items-center justify-between gap-gutter-md border-b border-light-outline-variant/70 dark:border-dark-outline-variant/70 pb-gutter-sm">' +
    '<div class="flex items-center gap-gutter-sm min-w-0">' +
    '<div class="w-9 h-9 rounded-full bg-light-surface-container-low dark:bg-dark-surface-container text-light-primary dark:text-dark-primary flex items-center justify-center shrink-0">' +
    '<span class="material-symbols-outlined" aria-hidden="true">auto_awesome</span>' +
    '</div>' +
    '<div class="min-w-0">' +
    `<h2 class="font-headline text-title-md text-light-on-surface dark:text-dark-on-surface">${escapeHtml(t.respTitle)}</h2>` +
    `<p class="font-label text-label-sm text-light-on-surface-variant dark:text-dark-on-surface-variant truncate">${escapeHtml(subtitleText)}</p>` +
    '</div>' +
    '</div>' +
    `<button type="button" data-copy-answer class="shrink-0 inline-flex items-center gap-1 px-3 py-1.5 rounded-full text-light-on-surface-variant dark:text-dark-on-surface-variant hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container hover:text-light-primary dark:hover:text-dark-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-primary font-label text-label-sm transition-colors duration-state-change">` +
    '<span class="material-symbols-outlined text-base" aria-hidden="true">content_copy</span>' +
    `<span class="copy-text">${escapeHtml(t.copyLabel)}</span>` +
    '</button>' +
    '</header>' +
    `<div class="agent-prose text-light-on-surface dark:text-dark-on-surface">${renderMarkdown(msg.content)}</div>` +
    sourcesHtml +
    followupsHtml;

  // Bind Copy button
  const copyBtn = article.querySelector('[data-copy-answer]');
  copyBtn?.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(msg.content);
      const labelSpan = copyBtn.querySelector('.copy-text');
      if (labelSpan) {
        labelSpan.textContent = I18N[state.lang].copiedLabel;
        window.setTimeout(() => {
          labelSpan.textContent = I18N[state.lang].copyLabel;
        }, 1600);
      }
    } catch {
      // Clipboard may be unavailable in insecure contexts
    }
  });

  // Bind interactive real source chips
  const detailBox = article.querySelector('.source-detail-box');
  let activeSourceIdx = -1;
  article.querySelectorAll('[data-source-index]').forEach((chip) => {
    chip.addEventListener('click', () => {
      const idx = Number(chip.getAttribute('data-source-index'));
      if (!detailBox || Number.isNaN(idx) || !sources[idx]) return;

      if (activeSourceIdx === idx && !detailBox.hidden) {
        detailBox.hidden = true;
        activeSourceIdx = -1;
        chip.setAttribute('aria-expanded', 'false');
        return;
      }

      article.querySelectorAll('[data-source-index]').forEach((c) => c.setAttribute('aria-expanded', 'false'));
      chip.setAttribute('aria-expanded', 'true');
      activeSourceIdx = idx;

      const src = sources[idx];
      const curT = I18N[state.lang];
      const metaHtml = src.meta
        ? `<span class="font-label text-label-sm opacity-80">${escapeHtml(src.meta)}</span>`
        : '';
      const excerptHtml = src.excerpt
        ? `<p class="font-body text-body-lg text-light-on-surface dark:text-dark-on-surface mt-1">${escapeHtml(src.excerpt)}</p>`
        : '';
      const detailHtml =
        src.type === 'quran' && src.detail
          ? `<p class="font-body text-label-lg text-light-on-surface-variant dark:text-dark-on-surface-variant mt-2"><strong>${escapeHtml(curT.tafsirLabel)}</strong> ${escapeHtml(src.detail)}</p>`
          : src.url
            ? `<a href="${escapeHtml(src.url)}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-1 mt-2 font-label text-label-sm text-light-primary dark:text-dark-primary underline">${escapeHtml(curT.openSourceLink)}</a>`
            : src.detail
              ? `<p class="font-label text-label-sm text-light-on-surface-variant dark:text-dark-on-surface-variant mt-1">${escapeHtml(src.detail)}</p>`
              : '';

      detailBox.className =
        'source-detail-box rounded-md p-gutter-md bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-light-tertiary dark:text-dark-tertiary';
      detailBox.innerHTML =
        '<div class="flex flex-wrap items-center justify-between gap-2">' +
        `<strong class="font-headline text-label-lg">${escapeHtml(src.title || src.label)}</strong>` +
        metaHtml +
        '</div>' +
        excerptHtml +
        detailHtml;
      detailBox.hidden = false;
    });
  });

  // Bind real follow-up queries to the live agent
  article.querySelectorAll('[data-followup]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (state.isSending) return;
      const mode = btn.getAttribute('data-followup');
      const curT = I18N[state.lang];
      const promptText =
        mode === 'simplify' ? curT.followupSimplifyPrompt : curT.followupPlanPrompt;
      void sendQuestionToAgent(promptText, []);
    });
  });

  return article;
}

function buildThinkingCard() {
  const t = I18N[state.lang];
  const card = document.createElement('article');
  card.id = 'thinking-card';
  card.className =
    'response-enter w-full bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant rounded-lg p-gutter-lg shadow-3d-card flex items-center justify-between gap-gutter-md';
  card.innerHTML =
    '<div class="flex items-center gap-gutter-sm">' +
    '<div class="w-9 h-9 rounded-full bg-light-surface-container-low dark:bg-dark-surface-container text-light-primary dark:text-dark-primary flex items-center justify-center shrink-0">' +
    '<span class="material-symbols-outlined" aria-hidden="true">auto_awesome</span>' +
    '</div>' +
    '<div>' +
    `<p class="font-headline text-title-md text-light-on-surface dark:text-dark-on-surface">${escapeHtml(t.thinkingTitle)}</p>` +
    `<p class="font-label text-label-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">${escapeHtml(t.thinkingSubtitle)}</p>` +
    '</div>' +
    '</div>' +
    '<div class="flex items-center gap-1.5" aria-hidden="true">' +
    '<span class="thinking-dot w-2.5 h-2.5 rounded-full bg-light-primary dark:bg-dark-primary"></span>' +
    '<span class="thinking-dot w-2.5 h-2.5 rounded-full bg-light-secondary dark:bg-dark-secondary"></span>' +
    '<span class="thinking-dot w-2.5 h-2.5 rounded-full bg-light-tertiary dark:bg-dark-tertiary"></span>' +
    '</div>';
  return card;
}

function buildErrorCard(errorMessage) {
  const t = I18N[state.lang];
  const card = document.createElement('article');
  card.className =
    'response-enter w-full bg-light-error-container/70 dark:bg-dark-error-container/50 border border-light-error/30 dark:border-dark-error/40 rounded-lg p-gutter-md flex flex-col sm:flex-row sm:items-center justify-between gap-gutter-md';
  card.innerHTML =
    '<div class="flex items-start gap-gutter-sm">' +
    '<span class="material-symbols-outlined text-light-error dark:text-dark-error mt-0.5" aria-hidden="true">error</span>' +
    '<div>' +
    `<p class="font-headline text-label-lg text-light-on-error-container dark:text-dark-on-error-container">${escapeHtml(t.errorTitle)}</p>` +
    `<p class="font-body text-label-sm text-light-on-error-container dark:text-dark-on-error-container opacity-90 mt-0.5">${escapeHtml(errorMessage)}</p>` +
    '</div>' +
    '</div>' +
    `<button type="button" data-retry-btn class="shrink-0 inline-flex items-center justify-center gap-1 px-gutter-md py-1.5 rounded-full bg-light-error dark:bg-dark-error text-light-on-error dark:text-dark-on-error font-label text-label-sm shadow-sm active:scale-95 transition-transform duration-state-change">${escapeHtml(t.retryLabel)}</button>`;

  card.querySelector('[data-retry-btn]')?.addEventListener('click', () => {
    if (!state.lastFailedSubmission || state.isSending) return;
    const { question, attachments } = state.lastFailedSubmission;
    card.remove();
    void sendQuestionToAgent(question, attachments, true);
  });

  return card;
}

function renderConversationStream() {
  chatStream.innerHTML = '';
  const lastAssistantIdx = state.messages.reduce(
    (acc, m, idx) => (m.role === 'assistant' ? idx : acc),
    -1
  );

  state.messages.forEach((msg, idx) => {
    if (msg.role === 'user') {
      chatStream.appendChild(buildUserMessageElement(msg));
    } else {
      chatStream.appendChild(buildAssistantMessageElement(msg, idx === lastAssistantIdx));
    }
  });
}

/* ---------- Live Backend API Calls ---------- */

async function fetchConversations() {
  try {
    const res = await fetch('/api/conversations');
    if (!res.ok) return;
    const data = await res.json();
    state.conversations = Array.isArray(data.conversations) ? data.conversations : [];
    renderHistory();
  } catch {
    // Keep clean empty state if backend is momentarily unreachable
  }
}

async function openConversation(conversationId) {
  if (state.isSending) return;
  try {
    const res = await fetch(`/api/conversations/${encodeURIComponent(conversationId)}`);
    if (!res.ok) return;
    const data = await res.json();
    state.activeConversationId = data.id;
    state.messages = Array.isArray(data.messages) ? data.messages : [];
    enterChatView(state.view === 'idle');
    renderConversationStream();
    renderHistory();
    closeMobileSidebar();
    scrollToLatest();
  } catch {
    showFeedback(I18N[state.lang].networkError, true);
  }
}

async function deleteConversation(conversationId) {
  if (state.isSending) return;
  try {
    const res = await fetch(`/api/conversations/${encodeURIComponent(conversationId)}`, {
      method: 'DELETE',
    });
    if (!res.ok) return;
    state.conversations = state.conversations.filter((c) => c.id !== conversationId);
    if (state.activeConversationId === conversationId) {
      resetToIdleView();
    } else {
      renderHistory();
    }
  } catch {
    showFeedback(I18N[state.lang].networkError, true);
  }
}

function setSendingState(sending) {
  state.isSending = sending;
  btnSend.disabled = sending;
  btnAttach.disabled = sending;
  sendIcon.textContent = sending ? 'hourglass_top' : 'arrow_upward';
  window.NoorScene3D?.setThinking(sending);
}

async function sendQuestionToAgent(rawQuestion, rawFiles = [], isRetry = false) {
  const t = I18N[state.lang];
  const trimmed = rawQuestion.trim();

  if (!trimmed && rawFiles.length === 0) {
    showFeedback(t.emptyValidation, true);
    chatInput.focus();
    return;
  }

  showFeedback('');
  setSendingState(true);

  let encodedAttachments = [];
  let previewMeta = [];

  try {
    if (rawFiles.length > 0 && rawFiles[0] instanceof File) {
      encodedAttachments = await Promise.all(
        rawFiles.map(async (f) => ({
          name: f.name,
          mime_type: f.type || 'application/octet-stream',
          content_base64: await readFileAsBase64(f),
        }))
      );
      previewMeta = rawFiles.map((f) => ({ name: f.name, mime_type: f.type }));
    } else if (rawFiles.length > 0) {
      encodedAttachments = rawFiles;
      previewMeta = rawFiles.map((f) => ({ name: f.name, mime_type: f.mime_type }));
    }
  } catch {
    setSendingState(false);
    showFeedback(t.networkError, true);
    return;
  }

  const displayQuestion =
    trimmed ||
    (state.lang === 'ar'
      ? 'لخّص وبسّط محتوى الملف المرفق بوضوح.'
      : 'Summarize and simplify the attached document clearly.');

  const wasIdle = state.view === 'idle';
  enterChatView(wasIdle);

  // Optimistically show the real user message + live thinking state
  if (!isRetry) {
    chatStream.appendChild(
      buildUserMessageElement({
        role: 'user',
        content: displayQuestion,
        attachments: previewMeta,
      })
    );
  }

  const thinkingCard = buildThinkingCard();
  chatStream.appendChild(thinkingCard);
  scrollToLatest();

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        conversation_id: state.activeConversationId,
        user_id: state.userId,
        question: trimmed,
        language: state.lang,
        attachments: encodedAttachments,
      }),
    });

    const payload = await res.json().catch(() => ({}));
    thinkingCard.remove();

    if (!res.ok) {
      let errDetail = `${t.errorTitle} (${res.status})`;
      if (typeof payload.detail === 'string' && payload.detail.trim()) {
        errDetail = payload.detail;
      } else if (Array.isArray(payload.detail) && payload.detail.length > 0) {
        errDetail = payload.detail.map((d) => d.msg || String(d)).join(' | ');
      }
      state.lastFailedSubmission = { question: trimmed, attachments: encodedAttachments };
      chatStream.appendChild(buildErrorCard(errDetail));
      scrollToLatest();
      return;
    }

    state.lastFailedSubmission = null;
    state.activeConversationId = payload.conversation_id;
    state.messages.push(payload.user_message, payload.assistant_message);
    renderConversationStream();
    scrollToLatest();
    await fetchConversations();
  } catch {
    thinkingCard.remove();
    state.lastFailedSubmission = { question: trimmed, attachments: encodedAttachments };
    chatStream.appendChild(buildErrorCard(t.networkError));
    scrollToLatest();
  } finally {
    setSendingState(false);
    chatInput.focus();
  }
}

/* ---------- Theme & Bilingual Language Sync ---------- */

function applyTheme() {
  const t = I18N[state.lang];
  htmlEl.classList.toggle('dark', state.isDark);
  themeIcon.textContent = state.isDark ? 'light_mode' : 'dark_mode';
  themeLabel.textContent = state.isDark ? t.lightBtn : t.darkBtn;
  localStorage.setItem(PREF_THEME_KEY, state.isDark ? 'dark' : 'light');
  window.NoorScene3D?.setTheme(state.isDark);
}

function applyLanguage(lang) {
  state.lang = lang === 'en' ? 'en' : 'ar';
  localStorage.setItem(PREF_LANG_KEY, state.lang);
  const t = I18N[state.lang];

  htmlEl.setAttribute('dir', t.dir);
  htmlEl.setAttribute('lang', t.lang);
  brandName.textContent = t.brandName;
  brandSub.textContent = t.brandSub;
  heroTitle.textContent = t.heroTitle;
  heroSubtitle.textContent = t.heroSubtitle;
  langLabel.textContent = t.langBtn;
  resetLabel.textContent = t.resetBtn;
  historyBtnLabel.textContent = t.historyBtnLabel;
  btnHistory.setAttribute('aria-label', t.historyTitle);
  historyTitle.textContent = t.historyTitle;
  newChatSideLabel.textContent = t.newChatSide;
  chatInput.placeholder = t.placeholder;
  chatInput.setAttribute('aria-label', t.inputAria);
  btnAttach.setAttribute('aria-label', t.attachAria);
  btnAttach.setAttribute('title', t.attachAria);
  btnSend.setAttribute('aria-label', t.sendAria);
  helperHint.textContent = t.hint;

  applyTheme();
  renderHistory();
  if (state.view === 'chat' && state.messages.length > 0) {
    renderConversationStream();
  }
  window.NoorScene3D?.setDirection();
}

/* ---------- Event Listeners ---------- */

btnTheme.addEventListener('click', () => {
  state.isDark = !state.isDark;
  applyTheme();
});

btnLang.addEventListener('click', () => {
  applyLanguage(state.lang === 'ar' ? 'en' : 'ar');
});

brandLink.addEventListener('click', (e) => {
  e.preventDefault();
  resetToIdleView();
});

btnReset.addEventListener('click', resetToIdleView);
btnNewChatSide.addEventListener('click', resetToIdleView);
btnHistory.addEventListener('click', toggleSidebar);
btnCloseHistory.addEventListener('click', closeMobileSidebar);
sidebarBackdrop.addEventListener('click', closeMobileSidebar);

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeMobileSidebar();
});

window.addEventListener(
  'scroll',
  () => {
    topHeader.classList.toggle('is-scrolled', window.scrollY > 12);
  },
  { passive: true }
);

historyList.addEventListener('click', (e) => {
  const deleteBtn = e.target.closest('[data-delete-id]');
  if (deleteBtn) {
    e.stopPropagation();
    void deleteConversation(deleteBtn.getAttribute('data-delete-id'));
    return;
  }

  const openBtn = e.target.closest('[data-history-id]');
  if (openBtn) {
    void openConversation(openBtn.getAttribute('data-history-id'));
  }
});

btnAttach.addEventListener('click', () => {
  if (!state.isSending) fileInput.click();
});

fileInput.addEventListener('change', () => {
  const t = I18N[state.lang];
  if (!fileInput.files || !fileInput.files.length) return;

  for (const file of Array.from(fileInput.files)) {
    if (state.pendingAttachments.length >= MAX_FILES) {
      showFeedback(t.maxFilesNotice, true);
      break;
    }
    if (file.size > MAX_FILE_BYTES) {
      showFeedback(`${t.fileTooLarge}${file.name}`, true);
      continue;
    }
    state.pendingAttachments.push(file);
  }
  fileInput.value = '';
  renderAttachments();
});

attachmentStrip.addEventListener('click', (e) => {
  const removeBtn = e.target.closest('[data-remove-att]');
  if (!removeBtn) return;
  const idx = Number(removeBtn.getAttribute('data-remove-att'));
  if (!Number.isNaN(idx)) {
    state.pendingAttachments.splice(idx, 1);
    renderAttachments();
  }
});

chatInput.addEventListener('input', () => {
  resizeTextarea();
  showFeedback('');
  window.NoorScene3D?.pulseTyping();
});

chatInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    chatForm.requestSubmit();
  }
});

chatForm.addEventListener('submit', (e) => {
  e.preventDefault();
  if (state.isSending) return;

  const question = chatInput.value;
  const files = [...state.pendingAttachments];

  if (!question.trim() && files.length === 0) {
    showFeedback(I18N[state.lang].emptyValidation, true);
    chatInput.focus();
    return;
  }

  chatInput.value = '';
  resizeTextarea();
  state.pendingAttachments = [];
  renderAttachments();

  void sendQuestionToAgent(question, files);
});

/* ---------- Bootstrap ---------- */
applyLanguage(state.lang);
resizeTextarea();
void fetchConversations();
