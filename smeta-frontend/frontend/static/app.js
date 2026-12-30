(function () {
  window.smartEngineerCloseEconomicsParams = function(e, saveOnClose) {
    if (e && e.preventDefault) e.preventDefault();
    if (e && e.stopPropagation) e.stopPropagation();
    try {
      if (typeof closeEconomicsParamsModal === 'function') {
        closeEconomicsParamsModal(saveOnClose || false);
        return;
      }
    } catch (_) {}
    var modal = document.getElementById('economicsParamsModal');
    if (modal) {
      modal.classList.add('hidden');
      modal.setAttribute('aria-hidden', 'true');
      modal.style.display = 'none';
    }
  };
  window.smartEngineerSaveEconomicsParams = function(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (e && e.stopPropagation) e.stopPropagation();
    var saveBtn = document.getElementById('ecoSaveBtn');
    try {
      if (typeof collectEcoBundleFromDom === 'function') {
        var bundle = collectEcoBundleFromDom();
        if (typeof setEcoRawStorageEntry === 'function') setEcoRawStorageEntry(bundle);
        if (typeof persistEconomicsWorkspaceToServer === 'function') void persistEconomicsWorkspaceToServer();
        if (typeof syncEnterpriseSettingsFromEcoMaterials === 'function') syncEnterpriseSettingsFromEcoMaterials();
      }
      if (typeof log === 'function') log('Экономические параметры сохранены');
      if (typeof showToast === 'function') showToast('Экономические параметры успешно сохранены', 'success');
      var statusEl = document.getElementById('ecoSaveStatus');
      if (statusEl) {
        statusEl.textContent = '✓ Сохранено';
        statusEl.style.opacity = '1';
        setTimeout(function() { if (statusEl) statusEl.style.opacity = '0'; }, 2500);
      }
      if (saveBtn) {
        var origText = saveBtn.textContent;
        saveBtn.textContent = '✓ Сохранено!';
        saveBtn.style.filter = 'brightness(1.2)';
        setTimeout(function() {
          saveBtn.textContent = origText;
          saveBtn.style.filter = '';
          if (typeof closeEconomicsParamsModal === 'function') {
            closeEconomicsParamsModal(false);
          } else {
            var m = document.getElementById('economicsParamsModal');
            if (m) { m.classList.add('hidden'); m.style.display = 'none'; }
          }
        }, 350);
      } else {
        if (typeof closeEconomicsParamsModal === 'function') closeEconomicsParamsModal(false);
      }
    } catch (err) {
      console.error('Ошибка сохранения:', err);
      if (typeof closeEconomicsParamsModal === 'function') closeEconomicsParamsModal(false);
    }
  };
  const tokenKey = "smart_engineer_demo_token";
  const $ = (id) => document.getElementById(id);
  const authScreen = $("authScreen");
  const userProfileModal = $("userProfileModal");
  const appLayout = $("appLayout");
  const loginForm = $("loginForm");
  const loginError = $("loginError");
  const loginInput = $("loginInput");
  const authLoginView = $("authLoginView");
  const passwordInput = $("passwordInput");
  const logoutBtn = $("logoutBtn");
  const userInfo = $("userInfo");
  const quotaDetails = $("quotaDetails");
  const fileInput = $("fileInput");
  const cadInput = $("cadInput");
  const btnAnalyze = $("btnAnalyze");
  const btnWord = $("btnWord");
  const btnExcel = $("btnExcel");
  const btnTdTk = $("btnTdTk");
  const btnTcp = $("btnTcp");
  const btnNorm = $("btnNorm");
  const btnCopy = $("btnCopy");
  const btnAskAi = $("btnAskAi");
  const btnRebuild = $("btnRebuild");
  const btnNewCalculation = $("btnNewCalculation");
  const btnToggleExpandResults = $("btnToggleExpandResults");
  const workspaceTabSelect = $("workspaceTabSelect");
  const btnParamsAnalysis = $("btnParamsAnalysis");
  const btnSupport = $("btnSupport");
  const btnExportCabinetStats = $("btnExportCabinetStats");
  const workspaceTime = $("workspaceTime");
  const workspaceConnection = $("workspaceConnection");
  const workspaceUserName = $("workspaceUserName");
  const workspaceQuotaDisplay = $("workspaceQuotaDisplay");
  const btnBackHome = $("btnBackHome");
  const btnPreviewFiles = $("btnPreviewFiles");
  const btnExportCenter = $("btnExportCenter");
  const workspaceBody = $("workspaceBody");
  const workspaceTools = $("workspaceTools");
  const workspaceToolsToggle = $("workspaceToolsToggle");
  const workspaceAnalysisShell = $("workspaceAnalysisShell");
  const workspaceMainIdle = $("workspaceMainIdle");
  const btnSidebarAskQuestion = $("btnSidebarAskQuestion");
  const requiredCounter = $("requiredCounter");
  const statusEl = $("status");
  const analysisProgressEl = $("analysisProgress");
  const workspaceStatusIdle = $("workspaceStatusIdle");
  const flowFill = $("flowFill");
  const flowPercent = $("flowPercent");
  const flowStepsEl = $("flowSteps");
  let workspaceAnalysisStepDefs = [];
  let workspaceStepsCompleted = 0;
  let analysisPanelVisualMode = "idle";
  const previewWrap = $("previewWrap");
  const previewPlaceholder = previewWrap?.querySelector(".preview-placeholder");
  const previewImg = $("previewImg");
  const setupPreviewWrap = $("setupPreviewWrap");
  const setupPreviewPlaceholder = $("setupPreviewPlaceholder");
  const setupPreviewImg = $("setupPreviewImg");
  const outResult = $("outResult");
  const outCad = $("outCad");
  const outTech = $("outTech");
  const outOtk = $("outOtk");
  const outGlossary = $("outGlossary");
  const outEconomics = $("outEconomics");
  const outLogs = $("outLogs");
  const clarificationsCard = $("clarificationsCard");
  const clarificationsList = $("clarificationsList");
  const clarifyModal = $("clarifyModal");
  const clarifyModalFields = $("clarifyModalFields");
  const clarifyModalCancel = $("clarifyModalCancel");
  const clarifyModalSubmit = $("clarifyModalSubmit");
  const askAiModal = $("askAiModal");
  const askAiHistory = $("askAiHistory");
  const askAiFields = $("askAiFields");
  const askAiAddParam = $("askAiAddParam");
  const askAiCancel = $("askAiCancel");
  const askAiSubmit = $("askAiSubmit");
  const exportModal = $("exportModal");
  const exportModalClose = $("exportModalClose");
  const exportWord = $("exportWord");
  const exportExcel = $("exportExcel");
  const exportTdTk = $("exportTdTk");
  const exportEstd = $("exportEstd");
  const exportNorm = $("exportNorm");
  const exportTcp = $("exportTcp");
  const exportPlannedCalc = $("exportPlannedCalc");
  const setupDrawingBtn = $("setupDrawingBtn");
  const setupCadBtn = $("setupCadBtn");
  const setupEnterpriseBtn = $("setupEnterpriseBtn");
  const setupEconomicsBtn = $("setupEconomicsBtn");
  const setupErpBtn = $("setupErpBtn");
  const setupTechProcessBtn = $("setupTechProcessBtn");
  const techProcessModal = $("techProcessModal");
  const techProcessCancel = $("techProcessCancel");
  const techProcessAssemblyBtn = $("techProcessAssemblyBtn");
  const techProcessMetalBtn = $("techProcessMetalBtn");
  const techProcessLaserBtn = $("techProcessLaserBtn");
  const techProcessAutoBtn = $("techProcessAutoBtn");
  const setupDrawingDropzone = $("setupDrawingDropzone");
  const erpIntegrationModal = $("erpIntegrationModal");
  const setupDrawingAttachedList = $("setupDrawingAttachedList");
  const setupDrawingEmptyHint = $("setupDrawingEmptyHint");
  const setupCadAttachedList = $("setupCadAttachedList");
  const setupCadEmptyHint = $("setupCadEmptyHint");
  const toggleAssemblyModeBtn = $("toggleAssemblyModeBtn");
  const btnModePart = $("btnModePart");
  const btnModeAssembly = $("btnModeAssembly");
  const analyzeSetupPrimary = $("analyzeSetupPrimary");
  const analyzeSetupAssembly = $("analyzeSetupAssembly");
  const setupAssemblyMainBtn = $("setupAssemblyMainBtn");
  const setupAssemblyPartsBtn = $("setupAssemblyPartsBtn");
  const setupAssemblySpecBtn = $("setupAssemblySpecBtn");
  const assemblyMainFileName = $("assemblyMainFileName");
  const assemblyPartsFileNames = $("assemblyPartsFileNames");
  const assemblySpecFileName = $("assemblySpecFileName");
  const assemblyPartsInput = $("assemblyPartsInput");
  const assemblySpecInput = $("assemblySpecInput");
  const analyzeLockedHint = $("analyzeLockedHint");
  const setupClarifyOpen = $("setupClarifyOpen");
  const setupExecuteBtn = $("setupExecuteBtn");
  const enterpriseParamsModal = $("enterpriseParamsModal");
  const enterpriseParamsFields = $("enterpriseParamsFields");
  const enterpriseParamsCancel = $("enterpriseParamsCancel");
  const enterpriseParamsSave = $("enterpriseParamsSave");
  const economicsParamsModal = $("economicsParamsModal");
  const drawer = $("drawer");
  const drawerTitle = $("drawerTitle");
  const drawerContent = $("drawerContent");
  const drawerClose = $("drawerClose");
  const materialCsvInput = $("materialCsvInput");
  const toolCsvInput = $("toolCsvInput");
  const saveSettingsBtn = $("saveSettingsBtn");
  const enterpriseFields = {
    employee_fot_per_month: $("employeeFot"),
    working_hours_per_month: $("workingHours"),
    labor_cost_per_hour: $("laborRate"),
    default_material_price_per_kg: $("materialDefaultPrice"),
    tool_cost_per_part: $("toolCost"),
    consumables_cost_per_part: $("consumablesCost"),
    overhead_percent: $("overheadPercent"),
    batch_size: $("batchSize"),
    material_prices_text: $("materialPrices"),
    tool_database_text: $("toolDatabase"),
  };
  let lastData = null;
  let activeRecord = null;
  let previewScale = 1;
  let currentQuota = null;
  let currentUserId = null;
  let lastSessionPayload = null;
  let cadReportText = "";
  let cadContextPayload = "";
  let currentTechProcess = "auto";
  let isAssemblyModeActive = false;
  let currentProjectClarifications = [];
  let lastBaseResultPlain = "";
  let requiredFilesLocked = false;
  let askAiReturnToAnalyzeSetup = false;
  let exportReturnToAnalyzeSetup = false;
  let enterpriseReturnToAnalyzeSetup = false;
  let erpReturnToAnalyzeSetup = false;
  let lastErpClientSnapshot = null;
  let economicsReturnToAnalyzeSetup = false;
  let cadBridgePollTimer = null;
  let activeCadBridgeId = null;
  let cadBridgeCarrier = null;
  let cadBridgeReportReady = false;
  let suppressDemoWorkspaceDefaults = false;
  let workspaceProfileAppliedForSession = false;
  let suppressEconomicsServerSync = false;
  let economicsServerSaveTimer = null;
  let analyzeSetupRequiredLocked = false;
  let analyzeSetupDeferredOpenTimer = null;
  let analyzeSetupHeroOutTimer = null;
  let analyzeSetupUiAnimTimer = null;
  const DEMO_USER_LOGIN = "demo";
  const USER_TEST_LOGIN = "user_test";
  const DRAWING_BTN_LABEL_EMPTY = "Прикрепите файл чертежа";
  const DRAWING_BTN_LABEL_ATTACHED = "Изображение чертежа";
  const PRIMARY_COMPACT_ANIM_MS = 580;
  const DRAWING_HERO_OUT_MS = 440;
  const ANALYZE_SETUP_UI_ANIM_MS = DRAWING_HERO_OUT_MS + PRIMARY_COMPACT_ANIM_MS + 220;
  const PLACEHOLDER_DEFAULT = "Предпросмотр чертежа";
  const SETUP_PREVIEW_DEFAULT = "Предпросмотр появится после выбора файла чертежа";
  const CLARIFY_STORE_KEY = "smart_engineer_project_clarifications";
  const ECON_PARAMS_STORE_KEY = "smart_engineer_project_economics_params";
  const ECON_IDLE_PROJECT_SLOT = "no_drawing::no_cad";
  const ECON_LAST_SAVED_SLOT_KEY = "smart_engineer_econ_last_saved_slot";
  function hasCadBridgeAnalyzeContext() {
    return cadBridgeReportReady && !!(cadReportText || "").trim();
  }
  function canRunWorkspaceAnalysis() {
    return !!(fileInput?.files?.length || cadInput?.files?.length || hasCadBridgeAnalyzeContext());
  }
  const ECON_STORAGE_VERSION = 3;
  const ECO_VAT_FACTOR = 1.22;
  const ECO_TABLES = {
    services: {
      title: "Расшифровка затрат на услуги сторонних организаций",
    },
  };
  const trainingChoiceModal = $("trainingChoiceModal");
  const trainingChoiceStart = $("trainingChoiceStart");
  const trainingChoiceSkip = $("trainingChoiceSkip");
  const trainingChoiceClose = $("trainingChoiceClose");
  const tourOverlay = $("tourOverlay");
  const tourSpotlight = $("tourSpotlight");
  const tourDimmerSvg = $("tourDimmerSvg");
  const tourDimMaskBg = $("tourDimMaskBg");
  const tourDimMaskFill = $("tourDimMaskFill");
  const tourDimMaskHole = $("tourDimMaskHole");
  const tourTitle = $("tourTitle");
  const tourStep = $("tourStep");
  const tourBody = $("tourBody");
  const tourPrev = $("tourPrev");
  const tourNext = $("tourNext");
  const tourSkip = $("tourSkip");
  let tourActive = false;
  let tourIndex = 0;
  let tourPrevIndex = -1;
  let tourAnalyzeSetupDemoAttached = false;
  let tourTimers = [];
  function clearTourTimers() {
    tourTimers.forEach((id) => window.clearTimeout(id));
    tourTimers = [];
  }
  function openTrainingChoiceModal() {
    if (!trainingChoiceModal) return;
    trainingChoiceModal.classList.remove("hidden");
    trainingChoiceModal.setAttribute("aria-hidden", "false");
  }
  function closeTrainingChoiceModal() {
    if (!trainingChoiceModal) return;
    trainingChoiceModal.classList.add("hidden");
    trainingChoiceModal.setAttribute("aria-hidden", "true");
  }
  function openTourOverlay() {
    if (!tourOverlay) return;
    syncTourDimmerSvgSize();
    tourOverlay.classList.remove("hidden");
    tourOverlay.setAttribute("aria-hidden", "false");
    clearTourSpotlight();
  }
  function closeTourOverlay() {
    if (!tourOverlay) return;
    tourOverlay.classList.add("hidden");
    tourOverlay.setAttribute("aria-hidden", "true");
    clearTourSpotlight();
  }
  function scrollIntoViewIfNeeded(el) {
    try {
      el.scrollIntoView({ block: "center", inline: "center", behavior: "smooth" });
    } catch (_) {}
  }
  function syncTourDimmerSvgSize() {
    const w = window.innerWidth;
    const h = window.innerHeight;
    if (tourDimmerSvg) {
      tourDimmerSvg.setAttribute("width", String(w));
      tourDimmerSvg.setAttribute("height", String(h));
      tourDimmerSvg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    }
    tourDimMaskBg?.setAttribute("width", String(w));
    tourDimMaskBg?.setAttribute("height", String(h));
    tourDimMaskFill?.setAttribute("width", String(w));
    tourDimMaskFill?.setAttribute("height", String(h));
  }
  function clearTourSpotlight() {
    if (tourSpotlight) tourSpotlight.style.opacity = "0";
    tourDimMaskHole?.setAttribute("width", "0");
    tourDimMaskHole?.setAttribute("height", "0");
  }
  function getUnionBoundingRect(els) {
    const list = (Array.isArray(els) ? els : [els]).filter(Boolean);
    if (!list.length) return null;
    let left = Infinity;
    let top = Infinity;
    let right = -Infinity;
    let bottom = -Infinity;
    for (const el of list) {
      const r = el.getBoundingClientRect();
      if (r.width <= 0 && r.height <= 0) continue;
      left = Math.min(left, r.left);
      top = Math.min(top, r.top);
      right = Math.max(right, r.right);
      bottom = Math.max(bottom, r.bottom);
    }
    if (left === Infinity) return null;
    return { left, top, width: right - left, height: bottom - top };
  }
  function setSpotlightToElement(el, pad = 10) {
    if (!tourSpotlight) return;
    if (!el || (Array.isArray(el) && !el.length)) {
      clearTourSpotlight();
      return;
    }
    syncTourDimmerSvgSize();
    const r = Array.isArray(el) ? getUnionBoundingRect(el) : el.getBoundingClientRect();
    if (!r) {
      clearTourSpotlight();
      return;
    }
    const left = Math.max(8, r.left - pad);
    const top = Math.max(8, r.top - pad);
    const width = Math.max(24, r.width + pad * 2);
    const height = Math.max(24, r.height + pad * 2);
    tourSpotlight.style.left = `${left}px`;
    tourSpotlight.style.top = `${top}px`;
    tourSpotlight.style.width = `${width}px`;
    tourSpotlight.style.height = `${height}px`;
    tourSpotlight.style.opacity = "1";
    tourDimMaskHole?.setAttribute("x", String(left));
    tourDimMaskHole?.setAttribute("y", String(top));
    tourDimMaskHole?.setAttribute("width", String(width));
    tourDimMaskHole?.setAttribute("height", String(height));
  }
  function refreshTourSpotlight() {
    if (!tourActive) return;
    const steps = getTourSteps();
    const step = steps[tourIndex];
    if (!step) return;
    setSpotlightToElement(step.target?.(), step.spotlightPad ?? 10);
  }
  function setTourCopy(step, idx, total) {
    if (tourTitle) tourTitle.textContent = step.title || "Обучение";
    if (tourStep) tourStep.textContent = `Шаг ${idx + 1} из ${total}`;
    if (tourBody) tourBody.textContent = step.body || "";
    if (tourPrev) tourPrev.disabled = idx === 0;
    if (tourNext) tourNext.textContent = idx === total - 1 ? "Завершить" : "Далее";
  }
  function defaultNormsState() {
    return {
      salary_main: "100000.00",
      add_salary: "8",
      insurance: "30",
      accident: "0.2",
      overhead_prod: "100",
      overhead_admin: "100",
      overhead_mgmt: "100",
      transport: "5",
      commercial: "5",
      profit_ext: "1",
      profit_own: "25",
    };
  }
  function defaultMaterialsState() {
    return {
      form4: { section1: [], section2: [] },
      form5: [],
      form6: [],
    };
  }
  function defaultLaborState() {
    return { salary: [], form7: [] };
  }
  function defaultPlannedCalcState() {
    return {
      product_name: "",
      calc_unit: "",
      tech_docs: "",
      totals: {},
    };
  }
  function normalizeMaterialsBucket(raw) {
    const empty = defaultMaterialsState();
    if (raw == null) return empty;
    if (Array.isArray(raw)) return empty;
    const f4 = raw.form4;
    if (Array.isArray(f4)) {
      return {
        form4: { section1: f4.map((x) => ({ ...x })), section2: [] },
        form5: Array.isArray(raw.form5) ? raw.form5.map((x) => ({ ...x })) : [],
        form6: Array.isArray(raw.form6) ? raw.form6.map((x) => ({ ...x })) : [],
      };
    }
    return {
      form4: {
        section1: Array.isArray(f4?.section1) ? f4.section1.map((x) => ({ ...x })) : [],
        section2: Array.isArray(f4?.section2) ? f4.section2.map((x) => ({ ...x })) : [],
      },
      form5: Array.isArray(raw.form5) ? raw.form5.map((x) => ({ ...x })) : [],
      form6: Array.isArray(raw.form6) ? raw.form6.map((x) => ({ ...x })) : [],
    };
  }
  function normalizeLaborRow(r) {
    if (!r || typeof r !== "object") return { work: "", worker: "", labor_mm: "", cost_mm: "", note: "" };
    return {
      work: String((r.work && String(r.work).trim()) || r.op_name || r.name || "").trim(),
      worker: String((r.worker && String(r.worker).trim()) || r.category || r.specialty || r.executor || "").trim(),
      labor_mm: String((r.labor_mm && String(r.labor_mm).trim()) || r.time_norm || r.hours || "").trim(),
      cost_mm: String((r.cost_mm && String(r.cost_mm).trim()) || r.rate || "").trim(),
      note: String(r.note || "").trim(),
    };
  }
  function normalizeLaborBucket(raw) {
    const empty = defaultLaborState();
    if (raw == null) return empty;
    if (Array.isArray(raw)) return { salary: raw.map(normalizeLaborRow), form7: [] };
    return {
      salary: Array.isArray(raw.salary) ? raw.salary.map(normalizeLaborRow) : [],
      form7: Array.isArray(raw.form7) ? raw.form7.map((x) => ({ ...x })) : [],
    };
  }
  function normalizeNormsBucket(raw) {
    return { ...defaultNormsState(), ...(typeof raw === "object" && raw !== null ? raw : {}) };
  }
  function normalizeServiceRow(r) {
    const base = emptyLaborForm7Row();
    if (!r || typeof r !== "object") return base;
    const legacy = "work_name" in r || "price_plan" in r || "price_fact" in r;
    const modern = !legacy && ("name" in r || "price" in r);
    if (modern) {
      const vatRaw = r.vat;
      const vat = vatRaw === "с НДС" ? "с НДС" : "без НДС";
      return {
        name: String(r.name ?? "").trim(),
        price: String(r.price ?? "").trim(),
        vat,
        docs: String(r.docs ?? "").trim(),
        org: String(r.org ?? "").trim(),
      };
    }
    const price = String(r.price_fact ?? r.price_plan ?? r.price ?? "").trim();
    return {
      name: String(r.work_name ?? r.name ?? "").trim(),
      price,
      vat: r.vat === "с НДС" ? "с НДС" : "без НДС",
      docs: String(r.docs ?? "").trim(),
      org: String(r.org_name ?? r.org ?? "").trim(),
    };
  }
  function normalizeServicesBucket(rows) {
    if (!Array.isArray(rows)) return [];
    return rows.map(normalizeServiceRow);
  }
  let ecoWizardMode = "file_manual";
  const ecoTableRowsState = {
    norms: defaultNormsState(),
    materials: defaultMaterialsState(),
    labor: defaultLaborState(),
    services: [],
  };
  let plannedCalcState = defaultPlannedCalcState();
  let plannedCalcTableReadOnly = false;
  let lastPlannedCalcExportPayload = null;
  let plannedCalcPreviewMode = false;
  let activeEcoTableName = null;
  function ecoParseNum(s) {
    if (s == null || s === "") return 0;
    const t = String(s).replace(/\s/g, "").replace(",", ".");
    const n = parseFloat(t);
    return Number.isFinite(n) ? n : 0;
  }
  function ecoFormatMoney(n) {
    return n.toLocaleString("ru-RU", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function plannedCalcFormatDisplay(raw) {
    const v = String(raw ?? "").trim();
    if (!v || v === "—") return v;
    const digits = v.replace(/\s/g, "").replace(",", ".");
    if (!/^-?\d+(\.\d+)?$/.test(digits)) return v;
    return ecoFormatMoney(ecoParseNum(v));
  }
  function plannedCalcParseCell(typed) {
    const v = String(typed ?? "").trim();
    if (!v || v === "—") return v;
    const cleaned = v.replace(/\s/g, "").replace(",", ".");
    if (!/^-?\d+(\.\d+)?$/.test(cleaned)) return v;
    const n = parseFloat(cleaned);
    return Number.isFinite(n) ? n.toFixed(2) : v;
  }
  function ecoNormDisplayForCell(unit, stored) {
    const raw = (stored ?? "").trim();
    if (!raw) return "";
    if (unit === "руб.") {
      const n = ecoParseNum(raw);
      return ecoFormatMoney(n);
    }
    if (unit === "%") {
      const n = ecoParseNum(String(raw).replace(/%/g, ""));
      if (!Number.isFinite(n)) return raw;
      const s = Number.isInteger(n) ? String(n) : String(n).replace(".", ",");
      return `${s}%`;
    }
    return raw;
  }
  function ecoNormParseCell(unit, typed) {
    const v = (typed ?? "").trim();
    if (!v) return "";
    if (unit === "руб.") {
      const cleaned = v.replace(/\s/g, "").replace(",", ".");
      const n = parseFloat(cleaned);
      return Number.isFinite(n) ? cleaned : v;
    }
    if (unit === "%") return String(ecoParseNum(v.replace(/%/g, "")));
    return v;
  }
  function ecoMaterialLineCost(consumption, price, vat) {
    const q = ecoParseNum(consumption);
    const p = ecoParseNum(price);
    const gross = q * p;
    if (vat === "с НДС") return gross / ECO_VAT_FACTOR;
    return gross;
  }
  function ecoForm7NetTotal(price, vat) {
    const p = ecoParseNum(price);
    if (vat === "с НДС") return p / ECO_VAT_FACTOR;
    return p;
  }
  const PLANNED_CALC_ROWS = [
    { code: "1", label: "Материальные затраты - всего:", indent: 0 },
    { code: "inc1", label: "в том числе:", indent: 1, muted: true },
    { code: "1.1", label: "приобретение сырья, материалов и вспомогательных материалов", indent: 2 },
    { code: "1.2", label: "приобретение полуфабрикатов", indent: 2 },
    { code: "1.3", label: "возвратные отходы", indent: 2 },
    { code: "1.4", label: "приобретение комплектующих изделий", indent: 2 },
    { code: "1.5", label: "оплата работ и услуг сторонних организаций производственного характера", indent: 2 },
    { code: "1.6", label: "транспортно-заготовительные затраты", indent: 2 },
    { code: "1.7", label: "топливо на технологические цели¹", indent: 2 },
    { code: "1.8", label: "энергия на технологические цели¹", indent: 2 },
    { code: "1.9", label: "тара и упаковка", indent: 2 },
    { code: "1.10", label: "затраты на изделия собственного производства", indent: 2 },
    { code: "2", label: "Затраты на оплату труда - всего:", indent: 0 },
    { code: "inc2", label: "в том числе:", indent: 1, muted: true },
    { code: "2.1", label: "основная заработная плата", indent: 2 },
    { code: "2.2", label: "дополнительная заработная плата", indent: 2 },
    { code: "3", label: "Страховые взносы на обязательное социальное страхование", indent: 0 },
    { code: "4", label: "Затраты на подготовку и освоение производства - всего:", indent: 0 },
    { code: "inc4", label: "в том числе:", indent: 1, muted: true },
    { code: "4.1", label: "пусковые затраты", indent: 2 },
    { code: "4.2", label: "затраты на подготовку и освоение новых видов продукции", indent: 2 },
    { code: "5", label: "Затраты на специальную технологическую оснастку", indent: 0 },
    { code: "6", label: "Затраты на специальное оборудование для научных (экспериментальных) работ²", indent: 0 },
    { code: "7", label: "Специальные затраты", indent: 0 },
    { code: "8", label: "Общепроизводственные затраты", indent: 0 },
    { code: "9", label: "Общехозяйственные затраты", indent: 0 },
    { code: "10", label: "Затраты на командировки", indent: 0 },
    { code: "11", label: "Прочие прямые затраты", indent: 0 },
    {
      code: "12",
      label: "Затраты по работам (услугам), выполняемым (оказываемым) сторонними организациями³",
      indent: 0,
    },
    { code: "13", label: "Производственная себестоимость", indent: 0 },
    { code: "14", label: "Коммерческие (внепроизводственные) затраты", indent: 0 },
    { code: "15", label: "Проценты по кредитам⁴", indent: 0 },
    { code: "16", label: "Административно-управленческие расходы⁵", indent: 0 },
    { code: "17", label: "Себестоимость продукции:", indent: 0 },
    { code: "inc17", label: "в том числе:", indent: 1, muted: true },
    { code: "inc17a", label: "привнесенные затраты", indent: 2 },
    { code: "inc17b", label: "собственные затраты", indent: 2 },
    { code: "18", label: "Прибыль", indent: 0 },
    { code: "19", label: "Цена продукции (без НДС)", indent: 0 },
    { code: "20", label: "НДС 22%", indent: 0 },
    { code: "21", label: "Цена продукции (с НДС)", indent: 0 },
  ];
  const PLANNED_PRESETS = {
    "1": "1598.00",
    "1.1": "666.00",
    "1.2": "344.00",
    "1.4": "344.00",
    "1.5": "244.00",
    "2": "432000.00",
    "2.1": "400000.00",
    "2.2": "32000.00",
    "3": "130464.00",
    "8": "400000.00",
    "9": "400000.00",
    "13": "1364062.00",
    "14": "68203.10",
    "16": "400000.00",
    "17": "1832265.10",
    inc17a: "1598.00",
    inc17b: "1830667.10",
    "18": "457682.76",
    "19": "2289947.86",
    "20": "503788.53",
    "21": "2793736.39",
  };
  function upgradeEcoBundleFromV2(b) {
    const tables = JSON.parse(JSON.stringify(b.tables || {}));
    const mats = tables.materials;
    const lab = tables.labor;
    tables.materials = normalizeMaterialsBucket(
      Array.isArray(mats) ? { form4: mats, form5: [], form6: [] } : mats
    );
    tables.labor = normalizeLaborBucket(lab);
    tables.norms = normalizeNormsBucket(tables.norms);
    return {
      ...b,
      v: ECON_STORAGE_VERSION,
      tables,
      planned_calc: defaultPlannedCalcState(),
    };
  }
  const ECON_LOCAL_BACKUP_KEY = "smart_engineer_economics_backup_v3";
  function peekEcoRawStorageEntry(slotKey) {
    try {
      const map = JSON.parse(sessionStorage.getItem(ECON_PARAMS_STORE_KEY) || "{}");
      if (map[slotKey]) return map[slotKey];
    } catch (_) {}
    try {
      const backup = JSON.parse(localStorage.getItem(ECON_LOCAL_BACKUP_KEY) || "null");
      if (backup) return backup;
    } catch (_) {}
    return null;
  }
  function getEcoRawStorageEntry() {
    return peekEcoRawStorageEntry(getProjectSessionKey());
  }
  function mirrorEcoEntryToWorkspaceSlots(entry) {
    let map = {};
    try {
      map = JSON.parse(sessionStorage.getItem(ECON_PARAMS_STORE_KEY) || "{}");
    } catch (_) {}
    const slot = getProjectSessionKey();
    map[slot] = entry;
    map[ECON_IDLE_PROJECT_SLOT] = entry;
    sessionStorage.setItem(ECON_PARAMS_STORE_KEY, JSON.stringify(map));
    try {
      sessionStorage.setItem(ECON_LAST_SAVED_SLOT_KEY, slot);
    } catch (_) {}
    try {
      localStorage.setItem(ECON_LOCAL_BACKUP_KEY, JSON.stringify(entry));
    } catch (_) {}
  }
  function setEcoRawStorageEntry(entry) {
    mirrorEcoEntryToWorkspaceSlots(entry);
    schedulePersistEconomicsWorkspace();
  }
  function normalizeEcoBundle(raw) {
    if (raw == null) return null;
    if (typeof raw === "object" && raw !== null && raw.v === ECON_STORAGE_VERSION) return raw;
    if (typeof raw === "object" && raw !== null && raw.v === 2) return upgradeEcoBundleFromV2(raw);
    if (typeof raw === "string" && raw.trim()) {
      return {
        v: ECON_STORAGE_VERSION,
        mode: "file_manual",
        fileLabel: null,
        mainFields: [],
        hasVat: false,
        cycle: [],
        tables: {},
        planned_calc: defaultPlannedCalcState(),
        legacyText: raw,
      };
    }
    return null;
  }
  function formatEcoBundleSummary(b) {
    if (!b || b.v !== ECON_STORAGE_VERSION) return "";
    const lines = [];
    lines.push(`Режим ввода: ${b.mode}`);
    if (b.fileLabel) lines.push(`Источник (файл): ${b.fileLabel}`);
    if (b.legacyText) lines.push(b.legacyText);
    const t = b.tables || {};
    const mat = normalizeMaterialsBucket(t.materials);
    const mCount =
      mat.form4.section1.length +
      mat.form4.section2.length +
      mat.form5.length +
      mat.form6.length;
    if (mCount) lines.push(`Материалы и комплектующие: ${mCount} поз.`);
    const lab = normalizeLaborBucket(t.labor);
    if (lab.salary.length) lines.push(`Оценка трудочасов: ${lab.salary.length} поз.`);
    const sn = (t.services && t.services.length) || 0;
    if (sn) lines.push(`${ECO_TABLES.services.title}: ${sn} поз.`);
    if (b.planned_calc?.product_name) lines.push(`Плановая калькуляция: ${b.planned_calc.product_name}`);
    return lines.join("\n");
  }
  function getEconomicsParamsText() {
    const raw = getEcoRawStorageEntry();
    const b = normalizeEcoBundle(raw);
    if (b) return formatEcoBundleSummary(b);
    if (typeof raw === "string") return raw;
    return "";
  }
  function saveEconomicsParamsText(value) {
    setEcoRawStorageEntry(value || "");
  }
  function getEconomicsParamsList() {
    return getEconomicsParamsText()
      .split("\n")
      .map((x) => x.trim())
      .filter(Boolean);
  }
  function saveEconomicsParamsList(list) {
    saveEconomicsParamsText((list || []).filter(Boolean).join("\n"));
  }
  function syncEcoMode(mode) {
    ecoWizardMode = mode;
    economicsParamsModal?.querySelectorAll(".eco-mode-opt").forEach((btn) => {
      if (!(btn instanceof HTMLElement)) return;
      btn.classList.toggle("selected", btn.dataset.mode === mode);
    });
    const modeIdx = { file_manual: 0, basic: 1, file_only: 2 };
    const msel = $("ecoModeSelector");
    if (msel) msel.style.setProperty("--eco-mode-index", String(modeIdx[mode] ?? 0));
    const fileStrip = $("ecoFileStrip");
    const manualBlock = $("ecoManualBlock");
    const detailBlock = $("ecoDetailBlock");
    const fileOnlyNotice = $("ecoFileOnlyNotice");
    if (mode === "file_only") {
      fileStrip?.classList.remove("hidden");
      fileOnlyNotice?.classList.remove("hidden");
      manualBlock?.classList.add("hidden");
    } else if (mode === "basic") {
      fileStrip?.classList.add("hidden");
      fileOnlyNotice?.classList.add("hidden");
      manualBlock?.classList.remove("hidden");
      detailBlock?.classList.remove("hidden");
    } else {
      fileStrip?.classList.remove("hidden");
      fileOnlyNotice?.classList.add("hidden");
      manualBlock?.classList.remove("hidden");
      detailBlock?.classList.remove("hidden");
    }
  }
  function collectEcoBundleFromDom() {
    const fileNameEl = $("ecoFileName");
    const label = (fileNameEl?.textContent || "").trim();
    syncPlannedCalcFromInputs();
    syncLaborCostMmFromNorms();
    return {
      v: ECON_STORAGE_VERSION,
      mode: ecoWizardMode,
      fileLabel: label && label !== "Файл не выбран" ? label : null,
      mainFields: [],
      hasVat: false,
      cycle: [],
      tables: JSON.parse(JSON.stringify(ecoTableRowsState)),
      planned_calc: JSON.parse(JSON.stringify(plannedCalcState)),
    };
  }
  function applyEcoBundleToDom(bundle) {
    if (!bundle || bundle.v !== ECON_STORAGE_VERSION) return;
    ecoWizardMode = bundle.mode || "file_manual";
    const t = bundle.tables || {};
    ecoTableRowsState.norms = normalizeNormsBucket(t.norms);
    ecoTableRowsState.materials = normalizeMaterialsBucket(t.materials);
    ecoTableRowsState.labor = normalizeLaborBucket(t.labor);
    ecoTableRowsState.services = normalizeServicesBucket(t.services);
    syncLaborCostMmFromNorms();
    plannedCalcState = { ...defaultPlannedCalcState(), ...(bundle.planned_calc || {}) };
    if (!plannedCalcState.totals || typeof plannedCalcState.totals !== "object") plannedCalcState.totals = {};
    if (bundle.fileLabel && $("ecoFileName")) $("ecoFileName").textContent = bundle.fileLabel;
    syncEcoMode(ecoWizardMode);
    applyPlannedCalcInputsToDom();
    updateEcoTableCount("services");
  }
  function loadEcoStateForCurrentProject() {
    const slot = getProjectSessionKey();
    let raw = peekEcoRawStorageEntry(slot);
    let bundle = normalizeEcoBundle(raw);
    if (!bundle) {
      const lastSaved = sessionStorage.getItem(ECON_LAST_SAVED_SLOT_KEY) || "";
      if (lastSaved && lastSaved !== slot) {
        bundle = normalizeEcoBundle(peekEcoRawStorageEntry(lastSaved));
      }
    }
    if (!bundle && slot !== ECON_IDLE_PROJECT_SLOT) {
      bundle = normalizeEcoBundle(peekEcoRawStorageEntry(ECON_IDLE_PROJECT_SLOT));
    }
    if (!bundle) {
      try {
        const localBackup = JSON.parse(localStorage.getItem(ECON_LOCAL_BACKUP_KEY) || "null");
        bundle = normalizeEcoBundle(localBackup);
      } catch (_) {}
    }
    if (bundle) {
      if (bundle.v === 2) bundle = upgradeEcoBundleFromV2(bundle);
      applyEcoBundleToDom(bundle);
    } else {
      const hasMemoryData =
        (ecoTableRowsState.materials?.form4?.section1?.length || 0) > 0 ||
        (ecoTableRowsState.materials?.form4?.section2?.length || 0) > 0 ||
        (ecoTableRowsState.materials?.form5?.length || 0) > 0 ||
        (ecoTableRowsState.materials?.form6?.length || 0) > 0 ||
        (ecoTableRowsState.labor?.salary?.length || 0) > 0 ||
        (ecoTableRowsState.services?.length || 0) > 0;
      if (!hasMemoryData) {
        ecoTableRowsState.norms = defaultNormsState();
        ecoTableRowsState.materials = defaultMaterialsState();
        ecoTableRowsState.labor = defaultLaborState();
        ecoTableRowsState.services = [];
        plannedCalcState = defaultPlannedCalcState();
        ecoWizardMode = "file_manual";
        if ($("ecoFileName")) $("ecoFileName").textContent = "Файл не выбран";
        syncEcoMode("file_manual");
        applyPlannedCalcInputsToDom();
      }
    }
    updateEcoTableCount("services");
    updateEcoTableCount("materials");
    updateEcoTableCount("labor");
    updateEcoTableCount("norms");
  }
  function updateEcoTableCount(tableName) {
    const el = document.getElementById(`cnt-${tableName}`);
    if (!el) return;
    let n = 0;
    if (tableName === "services") {
      n = (ecoTableRowsState.services || []).length;
    } else if (tableName === "materials") {
      const m = ecoTableRowsState.materials;
      if (m) {
        n = (m.form4?.section1?.length || 0) +
            (m.form4?.section2?.length || 0) +
            (m.form5?.length || 0) +
            (m.form6?.length || 0);
      }
    } else if (tableName === "labor") {
      const l = ecoTableRowsState.labor;
      if (l) {
        n = (l.salary?.length || 0) + (l.form7?.length || 0);
      }
    } else if (tableName === "norms") {
      const norms = ecoTableRowsState.norms || {};
      n = Object.values(norms).filter((v) => String(v ?? "").trim()).length;
    }
    el.textContent = n === 0 ? "— строк" : `${n} ${n === 1 ? "строка" : n < 5 ? "строки" : "строк"}`;
  }
  function emptyMaterialRow() {
    return {
      name: "",
      unit: "",
      consumption: "",
      price: "",
      vat: "без НДС",
      docs: "",
      supplier: "",
    };
  }
  function emptyLaborSalaryRow() {
    return { work: "", worker: "", labor_mm: "", cost_mm: "", note: "" };
  }
  function emptyLaborForm7Row() {
    return { name: "", price: "", vat: "без НДС", docs: "", org: "" };
  }
  function renderMaterialsThead(thead, opts) {
    const nameHeader = opts.nameHeader ?? "Наименование";
    const priceHeader = opts.priceHeader ?? "цена за единицу измерения (руб.)";
    const costHeader = opts.costHeader ?? "затраты (руб.)";
    thead.innerHTML = `
      <tr class="eco-material-head-row">
        <th style="width:52px">№ п/п</th>
        <th>${escHtml(nameHeader)}</th>
        <th style="width:72px">Единица измерения</th>
        <th style="width:86px">расход на единицу продукции</th>
        <th style="width:92px">${escHtml(priceHeader)}</th>
        <th style="width:100px">Наличие НДС в цене за ед. измерения</th>
        <th style="width:88px">${escHtml(costHeader)}</th>
        <th>обоснование цены поставки. Первичные документы (номер и дата договора, счета, иное)</th>
        <th>наименование организации-поставщика (подрядчик, исполнитель)</th>
        <th style="width:40px"></th>
      </tr>`;
  }
  function sumMaterialPriceCol(rows) {
    return rows.reduce((acc, r) => acc + ecoParseNum(r.price), 0);
  }
  function setMaterialSummaryRow(tr, priceSum, costSum) {
    if (!tr) return;
    const tds = tr.children;
    if (tds[1]) tds[1].textContent = ecoFormatMoney(priceSum);
    if (tds[3]) tds[3].textContent = ecoFormatMoney(costSum);
  }
  function refreshForm4MaterialTotals(wrap) {
    const m = ecoTableRowsState.materials;
    const s1 = m.form4.section1;
    const s2 = m.form4.section2;
    const grandTr = wrap.querySelector('[data-eco-mat-total="form4-grand"]');
    if (grandTr) {
      const costTd = grandTr.children[1];
      if (costTd) costTd.textContent = ecoFormatMoney(sumMaterialCost([...s1, ...s2]));
    }
    setMaterialSummaryRow(wrap.querySelector('[data-eco-mat-total="form4-s1"]'), sumMaterialPriceCol(s1), sumMaterialCost(s1));
    setMaterialSummaryRow(wrap.querySelector('[data-eco-mat-total="form4-s2"]'), sumMaterialPriceCol(s2), sumMaterialCost(s2));
  }
  function refreshForm5MaterialTotals(wrap) {
    const rows = ecoTableRowsState.materials.form5;
    const grandTr = wrap.querySelector('[data-eco-mat-total="form5-grand"]');
    if (grandTr) {
      const costTd = grandTr.children[1];
      if (costTd) costTd.textContent = ecoFormatMoney(sumMaterialCost(rows));
    }
    setMaterialSummaryRow(wrap.querySelector('[data-eco-mat-total="form5-section"]'), sumMaterialPriceCol(rows), sumMaterialCost(rows));
  }
  function refreshForm6MaterialTotals(wrap) {
    const rows = ecoTableRowsState.materials.form6;
    setMaterialSummaryRow(wrap.querySelector('[data-eco-mat-total="form6-section"]'), sumMaterialPriceCol(rows), sumMaterialCost(rows));
  }
  function bindMaterialRowInputs(tr, sectionGetter, indexInSection, rerender, onTotalsChange) {
    const row = sectionGetter()[indexInSection];
    const inpName = tr.querySelector('[data-eco-material="name"]');
    const inpUnit = tr.querySelector('[data-eco-material="unit"]');
    const inpConsumption = tr.querySelector('[data-eco-material="consumption"]');
    const inpPrice = tr.querySelector('[data-eco-material="price"]');
    const inpCost = tr.querySelector('[data-eco-material="cost"]');
    const inpDocs = tr.querySelector('[data-eco-material="docs"]');
    const inpSupplier = tr.querySelector('[data-eco-material="supplier"]');
    const sel = tr.querySelector("select");
    const syncRowCost = () => {
      const cost = ecoMaterialLineCost(row.consumption, row.price, row.vat);
      if (inpCost) inpCost.value = ecoFormatMoney(cost);
      onTotalsChange?.();
    };
    inpName?.addEventListener("input", () => {
      row.name = inpName.value;
    });
    inpUnit?.addEventListener("input", () => {
      row.unit = inpUnit.value;
    });
    inpConsumption?.addEventListener("input", () => {
      row.consumption = inpConsumption.value;
      syncRowCost();
    });
    inpPrice?.addEventListener("input", () => {
      row.price = inpPrice.value;
      syncRowCost();
    });
    inpDocs?.addEventListener("input", () => {
      row.docs = inpDocs.value;
    });
    inpSupplier?.addEventListener("input", () => {
      row.supplier = inpSupplier.value;
    });
    sel?.addEventListener("change", () => {
      row.vat = sel.value;
      syncRowCost();
    });
    syncRowCost();
  }
  function appendMaterialDataRow(tbody, numLabel, row, sectionGetter, indexInSection, rerender, onTotalsChange) {
    const tr = document.createElement("tr");
    const costVal = ecoMaterialLineCost(row.consumption, row.price, row.vat);
    tr.innerHTML = `
      <td class="eco-cell-muted">${escHtml(numLabel)}</td>
      <td class="eco-cell-material-name"><input type="text" data-eco-material="name" value="${escHtml(row.name)}" autocomplete="off" /></td>
      <td class="eco-cell-yellow"><input type="text" data-eco-material="unit" value="${escHtml(row.unit)}" autocomplete="off" /></td>
      <td class="eco-cell-yellow"><input type="text" data-eco-material="consumption" value="${escHtml(row.consumption)}" autocomplete="off" /></td>
      <td class="eco-cell-yellow"><input type="text" data-eco-material="price" value="${escHtml(row.price)}" autocomplete="off" /></td>
      <td class="eco-cell-vat">
        <select class="eco-vat-select">
          <option value="без НДС" ${row.vat === "без НДС" ? "selected" : ""}>без НДС</option>
          <option value="с НДС" ${row.vat === "с НДС" ? "selected" : ""}>с НДС</option>
        </select>
      </td>
      <td class="eco-cell-calc"><input type="text" data-eco-material="cost" readonly tabindex="-1" value="${escHtml(ecoFormatMoney(costVal))}" /></td>
      <td class="eco-cell-green"><input type="text" data-eco-material="docs" value="${escHtml(row.docs)}" placeholder="заполняется после анализа" autocomplete="off" /></td>
      <td class="eco-cell-green"><input type="text" data-eco-material="supplier" value="${escHtml(row.supplier)}" placeholder="заполняется после анализа" autocomplete="off" /></td>
      <td></td>`;
    const delTd = tr.lastElementChild;
    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.textContent = "×";
    delBtn.className = "eco-material-row-del";
    delBtn.title = "Удалить строку";
    delBtn.addEventListener("click", () => {
      sectionGetter().splice(indexInSection, 1);
      rerender();
    });
    delTd.appendChild(delBtn);
    tbody.appendChild(tr);
    bindMaterialRowInputs(tr, sectionGetter, indexInSection, rerender, onTotalsChange);
  }
  function sumMaterialCost(rows) {
    return rows.reduce((acc, r) => acc + ecoMaterialLineCost(r.consumption, r.price, r.vat), 0);
  }
  function sumMaterialPriceCol(rows) {
    return rows.reduce((acc, r) => acc + ecoParseNum(r.price), 0);
  }
  function renderForm4Section() {
    const wrap = document.createElement("div");
    wrap.className = "eco-table-section eco-material-form-wrap";
    const rr = () => openEcoTableModal("materials");
    const refreshTotals = () => refreshForm4MaterialTotals(wrap);
    const table = document.createElement("table");
    table.className = "eco-data-table eco-materials-table";
    const thead = document.createElement("thead");
    renderMaterialsThead(thead, {
      costHeader: "затраты¹ (руб.)",
    });
    const tbody = document.createElement("tbody");
    const m = ecoTableRowsState.materials;
    const s1 = m.form4.section1;
    const s2 = m.form4.section2;
    const grand = sumMaterialCost([...s1, ...s2]);
    const addGrand = document.createElement("tr");
    addGrand.setAttribute("data-eco-mat-total", "form4-grand");
    addGrand.innerHTML = `<td colspan="6" class="eco-cell-strong">ВСЕГО по разделу 1 и 2:</td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(grand))}</td><td colspan="3"></td>`;
    tbody.appendChild(addGrand);
    const h1 = document.createElement("tr");
    h1.innerHTML = `<td colspan="10" class="eco-cell-strong">1. Сырьё и основные материалы:</td>`;
    tbody.appendChild(h1);
    s1.forEach((row, i) => {
      appendMaterialDataRow(tbody, `${i + 1}.1`, row, () => m.form4.section1, i, rr, refreshTotals);
    });
    const tot1 = sumMaterialCost(s1);
    const p1 = sumMaterialPriceCol(s1);
    const rTot1 = document.createElement("tr");
    rTot1.setAttribute("data-eco-mat-total", "form4-s1");
    rTot1.innerHTML = `<td colspan="4" class="eco-cell-strong">ИТОГО по разделу 1</td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(p1))}</td><td></td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(tot1))}</td><td colspan="3"></td>`;
    tbody.appendChild(rTot1);
    const h2 = document.createElement("tr");
    h2.innerHTML = `<td colspan="10" class="eco-cell-strong">2. Вспомогательные материалы:</td>`;
    tbody.appendChild(h2);
    s2.forEach((row, i) => {
      appendMaterialDataRow(tbody, `${i + 1}.2`, row, () => m.form4.section2, i, rr, refreshTotals);
    });
    const tot2 = sumMaterialCost(s2);
    const p2 = sumMaterialPriceCol(s2);
    const rTot2 = document.createElement("tr");
    rTot2.setAttribute("data-eco-mat-total", "form4-s2");
    rTot2.innerHTML = `<td colspan="4" class="eco-cell-strong">ИТОГО по разделу 2</td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(p2))}</td><td></td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(tot2))}</td><td colspan="3"></td>`;
    tbody.appendChild(rTot2);
    table.appendChild(thead);
    table.appendChild(tbody);
    wrap.appendChild(table);
    const btnRow = document.createElement("div");
    btnRow.className = "eco-table-section-actions";
    const b1 = document.createElement("button");
    b1.type = "button";
    b1.className = "secondary-btn";
    b1.textContent = "+ Строка раздела 1";
    b1.addEventListener("click", () => {
      m.form4.section1.push(emptyMaterialRow());
      rr();
    });
    const b2 = document.createElement("button");
    b2.type = "button";
    b2.className = "secondary-btn";
    b2.textContent = "+ Строка раздела 2";
    b2.addEventListener("click", () => {
      m.form4.section2.push(emptyMaterialRow());
      rr();
    });
    btnRow.appendChild(b1);
    btnRow.appendChild(b2);
    wrap.appendChild(btnRow);
    const foot = document.createElement("div");
    foot.className = "eco-norms-footnote";
    foot.innerHTML =
      "¹ Затраты на поставляемую продукцию включаются в цену продукции без учёта НДС, за исключением случаев, когда продукция не подлежит НДС или организация не является плательщиком НДС (НК РФ). В таких случаях затраты указываются с учётом НДС.";
    wrap.appendChild(foot);
    return wrap;
  }
  function renderForm5Section() {
    const wrap = document.createElement("div");
    wrap.className = "eco-table-section eco-material-form-wrap";
    const rr = () => openEcoTableModal("materials");
    const refreshTotals = () => refreshForm5MaterialTotals(wrap);
    const table = document.createElement("table");
    table.className = "eco-data-table eco-materials-table";
    const thead = document.createElement("thead");
    renderMaterialsThead(thead, {
      nameHeader: "Наименование¹",
      priceHeader: "цена за единицу измерения² (руб.)",
      costHeader: "затраты (руб.)",
    });
    const tbody = document.createElement("tbody");
    const rows = ecoTableRowsState.materials.form5;
    const sumCost = sumMaterialCost(rows);
    const sumP = sumMaterialPriceCol(rows);
    const r0 = document.createElement("tr");
    r0.setAttribute("data-eco-mat-total", "form5-grand");
    r0.innerHTML = `<td colspan="6" class="eco-cell-strong">ВСЕГО:</td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(sumCost))}</td><td colspan="3"></td>`;
    tbody.appendChild(r0);
    const h = document.createElement("tr");
    h.innerHTML = `<td colspan="10" class="eco-cell-strong">1. Покупные полуфабрикаты:</td>`;
    tbody.appendChild(h);
    rows.forEach((row, i) => {
      appendMaterialDataRow(tbody, `1.${i + 1}`, row, () => ecoTableRowsState.materials.form5, i, rr, refreshTotals);
    });
    const rt = document.createElement("tr");
    rt.setAttribute("data-eco-mat-total", "form5-section");
    rt.innerHTML = `<td colspan="4" class="eco-cell-strong">ИТОГО</td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(sumP))}</td><td></td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(sumCost))}</td><td colspan="3"></td>`;
    tbody.appendChild(rt);
    table.appendChild(thead);
    table.appendChild(tbody);
    wrap.appendChild(table);
    const btnRow = document.createElement("div");
    btnRow.className = "eco-table-section-actions";
    const b = document.createElement("button");
    b.type = "button";
    b.className = "secondary-btn";
    b.textContent = "+ Добавить позицию";
    b.addEventListener("click", () => {
      ecoTableRowsState.materials.form5.push(emptyMaterialRow());
      rr();
    });
    btnRow.appendChild(b);
    wrap.appendChild(btnRow);
    const foot = document.createElement("div");
    foot.className = "eco-norms-footnote";
    foot.innerHTML =
      "¹ Расчёт представляется по каждой номенклатурной позиции. ² Затраты без НДС, иначе — см. пояснительную записку (НК РФ).";
    wrap.appendChild(foot);
    return wrap;
  }
  function renderForm6Section() {
    const wrap = document.createElement("div");
    wrap.className = "eco-table-section eco-material-form-wrap";
    const rr = () => openEcoTableModal("materials");
    const refreshTotals = () => refreshForm6MaterialTotals(wrap);
    const table = document.createElement("table");
    table.className = "eco-data-table eco-materials-table";
    const thead = document.createElement("thead");
    renderMaterialsThead(thead, {
      costHeader: "затраты¹ (руб.)",
    });
    const tbody = document.createElement("tbody");
    const rows = ecoTableRowsState.materials.form6;
    const sumCost = sumMaterialCost(rows);
    const sumP = sumMaterialPriceCol(rows);
    const h = document.createElement("tr");
    h.innerHTML = `<td colspan="10" class="eco-cell-strong">Приобретение комплектующих изделий:</td>`;
    tbody.appendChild(h);
    rows.forEach((row, i) => {
      appendMaterialDataRow(tbody, `${i + 1}`, row, () => ecoTableRowsState.materials.form6, i, rr, refreshTotals);
    });
    const rt = document.createElement("tr");
    rt.setAttribute("data-eco-mat-total", "form6-section");
    rt.innerHTML = `<td colspan="4" class="eco-cell-strong">ИТОГО</td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(sumP))}</td><td></td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(sumCost))}</td><td colspan="3"></td>`;
    tbody.appendChild(rt);
    table.appendChild(thead);
    table.appendChild(tbody);
    wrap.appendChild(table);
    const btnRow = document.createElement("div");
    btnRow.className = "eco-table-section-actions";
    const b = document.createElement("button");
    b.type = "button";
    b.className = "secondary-btn";
    b.textContent = "+ Добавить позицию";
    b.addEventListener("click", () => {
      ecoTableRowsState.materials.form6.push(emptyMaterialRow());
      rr();
    });
    btnRow.appendChild(b);
    wrap.appendChild(btnRow);
    const foot = document.createElement("div");
    foot.className = "eco-norms-footnote";
    foot.innerHTML =
      "¹ Расчёт цен на покупные комплектующие по каждой номенклатурной позиции. ² Затраты без НДС, иначе — см. пояснительную записку (НК РФ).";
    wrap.appendChild(foot);
    return wrap;
  }
  function renderEcoMaterialsInto(mount) {
    mount.appendChild(renderForm4Section());
    mount.appendChild(renderForm5Section());
    mount.appendChild(renderForm6Section());
  }
  function renderEcoNormsInto(mount) {
    const wrap = document.createElement("div");
    wrap.className = "eco-table-section eco-norms-wrap";
    const table = document.createElement("table");
    table.className = "eco-data-table eco-norms-table";
    const thead = document.createElement("thead");
    thead.innerHTML = `
      <tr>
        <th>№ п/п</th><th>Наименование</th><th>Единица измерения</th><th>Значение</th>
      </tr>`;
    const tbody = document.createElement("tbody");
    const n = ecoTableRowsState.norms;
    const rowsDef = [
      ["1", "среднемесячная заработная плата основных работников¹", "руб.", "salary_main"],
      ["2", "дополнительная заработная плата", "%", "add_salary"],
      ["3", "Отчисления от фонда оплаты труда, в том числе:", "-", null],
      ["3.1", "страховые взносы", "%", "insurance"],
      ["3.2", "страховые взносы на обязательное страхование от несчастных случаев на производстве и профессиональных заболеваний", "%", "accident"],
      ["4", "Норматив общепроизводственных затрат", "%", "overhead_prod"],
      ["5", "Норматив общехозяйственных затрат", "%", "overhead_admin"],
      ["6", "Норматив административно-управленческих расходов", "%", "overhead_mgmt"],
      ["7", "Норматив транспортно-заготовительных затрат", "%", "transport"],
      ["8", "Норматив коммерческих (внепроизводственных) затрат", "%", "commercial"],
      ["9", "Рентабельность прибыли, в том числе:", "-", null],
      ["9.1", "от привнесенных затрат", "%", "profit_ext"],
      ["9.2", "от собственных затрат", "%", "profit_own"],
    ];
    rowsDef.forEach(([num, title, unit, key]) => {
      const tr = document.createElement("tr");
      if (!key) {
        tr.innerHTML = `<td class="eco-cell-muted">${escHtml(num)}</td><td>${escHtml(title)}</td><td class="eco-cell-muted">${escHtml(unit)}</td><td class="eco-cell-muted"></td>`;
      } else {
        const val = n[key] ?? "";
        const tdN = document.createElement("td");
        tdN.className = "eco-cell-muted";
        tdN.textContent = num;
        const tdT = document.createElement("td");
        tdT.textContent = title;
        const tdU = document.createElement("td");
        tdU.className = "eco-cell-muted";
        tdU.textContent = unit;
        const tdV = document.createElement("td");
        tdV.className = "eco-cell-yellow";
        const inp = document.createElement("input");
        inp.type = "text";
        inp.autocomplete = "off";
        inp.inputMode = unit === "руб." ? "decimal" : "numeric";
        inp.value = ecoNormDisplayForCell(unit, val);
        inp.addEventListener("input", () => {
          ecoTableRowsState.norms[key] = ecoNormParseCell(unit, inp.value);
          if (key === "salary_main") refreshLaborSalaryCalcsInDom();
        });
        inp.addEventListener("blur", () => {
          inp.value = ecoNormDisplayForCell(unit, ecoTableRowsState.norms[key]);
          if (key === "salary_main") refreshLaborSalaryCalcsInDom();
        });
        tdV.appendChild(inp);
        tr.appendChild(tdN);
        tr.appendChild(tdT);
        tr.appendChild(tdU);
        tr.appendChild(tdV);
      }
      tbody.appendChild(tr);
    });
    table.appendChild(thead);
    table.appendChild(tbody);
    wrap.appendChild(table);
    const foot = document.createElement("div");
    foot.className = "eco-norms-footnote";
    foot.innerHTML =
      "¹ К основным работникам относятся основные производственные рабочие, инженерно-технические и другие категории работников, непосредственно участвующие в процессе производства продукции.";
    wrap.appendChild(foot);
    mount.appendChild(wrap);
  }
  function laborSalaryRowGroups(rows) {
    const groups = [];
    let i = 0;
    while (i < rows.length) {
      let len = 1;
      while (i + len < rows.length && !(rows[i + len].work || "").trim()) len++;
      groups.push({ start: i, len });
      i += len;
    }
    return groups;
  }
  function laborNormSalaryMain() {
    return String(ecoTableRowsState.norms?.salary_main ?? "").trim();
  }
  function laborRowCostMm(row) {
    const stored = String(row?.cost_mm ?? "").trim();
    if (stored) return stored;
    return laborNormSalaryMain();
  }
  function syncLaborCostMmFromNorms(force = false) {
    const norm = laborNormSalaryMain();
    if (!norm) return;
    const rows = ecoTableRowsState.labor?.salary;
    if (!Array.isArray(rows)) return;
    rows.forEach((row) => {
      if (force || !String(row.cost_mm ?? "").trim()) row.cost_mm = norm;
    });
  }
  function refreshLaborSalaryCalcsInDom() {
    if (activeEcoTableName !== "labor") return;
    syncLaborCostMmFromNorms(true);
    const cost = ecoParseNum(laborNormSalaryMain());
    const costDisplay = ecoNormDisplayForCell("руб.", laborNormSalaryMain());
    document.querySelectorAll('#ecoTableMount input[data-eco-labor="cost_mm"]').forEach((inp) => {
      inp.value = costDisplay;
    });
    document.querySelectorAll("#ecoTableMount tbody tr").forEach((tr) => {
      const inpLabor = tr.querySelector('input[data-eco-labor="labor_mm"]');
      const inpZp = tr.querySelector('input[data-eco-labor="zp"]');
      if (!inpLabor || !inpZp) return;
      inpZp.value = ecoFormatMoney(ecoParseNum(inpLabor.value) * cost);
    });
    refreshLaborSalaryTotals(document.querySelector('[data-eco-labor-total="salary"]'));
  }
  function bindLaborSalaryRow(tr, index, refreshTotals) {
    const row = ecoTableRowsState.labor.salary[index];
    const inpWork = tr.querySelector('input[data-eco-labor="work"]');
    const inpWorker = tr.querySelector('input[data-eco-labor="worker"]');
    const inpLabor = tr.querySelector('input[data-eco-labor="labor_mm"]');
    const inpZp = tr.querySelector('input[data-eco-labor="zp"]');
    const inpNote = tr.querySelector('input[data-eco-labor="note"]');
    const syncZpField = () => {
      const v = ecoParseNum(row.labor_mm) * ecoParseNum(laborRowCostMm(row));
      if (inpZp) inpZp.value = ecoFormatMoney(v);
      refreshTotals?.();
    };
    inpWork?.addEventListener("input", () => {
      row.work = inpWork.value;
    });
    inpWorker?.addEventListener("input", () => {
      row.worker = inpWorker.value;
    });
    inpLabor?.addEventListener("input", () => {
      row.labor_mm = inpLabor.value;
      syncZpField();
    });
    inpNote?.addEventListener("input", () => {
      row.note = inpNote.value;
    });
    syncZpField();
  }
  function refreshLaborSalaryTotals(trTot) {
    if (!trTot) return;
    const salaryRows = ecoTableRowsState.labor.salary;
    const totSal = salaryRows.reduce(
      (a, r) => a + ecoParseNum(r.labor_mm) * ecoParseNum(laborRowCostMm(r)),
      0
    );
    const td = trTot.querySelector("[data-eco-labor-total-val]");
    if (td) td.textContent = ecoFormatMoney(totSal);
  }
  function renderEcoLaborInto(mount) {
    const rr = () => openEcoTableModal("labor");
    syncLaborCostMmFromNorms();
    const sec1 = document.createElement("div");
    sec1.className = "eco-table-section eco-material-form-wrap";
    const t1 = document.createElement("table");
    t1.className = "eco-data-table eco-materials-table";
    const h1 = document.createElement("thead");
    h1.innerHTML = `
      <tr>
        <th colspan="8" class="eco-material-banner-cell">
          <div class="eco-material-banner eco-labor-salary-banner"></div>
        </th>
      </tr>
      <tr class="eco-material-head-row">
        <th rowspan="2" style="width:44px">№ п/п</th>
        <th rowspan="2">Наименование и состав работ</th>
        <th rowspan="2">Основные работники¹, привлекаемые к выполнению работ</th>
        <th colspan="3">Трудоёмкость и заработная плата, учтённые при расчёте цены</th>
        <th rowspan="2" style="width:96px">Примечание</th>
        <th rowspan="2" class="eco-material-actions-head"></th>
      </tr>
      <tr class="eco-material-head-row">
        <th style="width:108px">трудоёмкость выполнения работ (человеко-месяц²)</th>
        <th style="width:104px">стоимость человеко-месяца (руб.)</th>
        <th style="width:112px">основная заработная плата (гр.4 × гр.5)</th>
      </tr>`;
    const b1 = document.createElement("tbody");
    const salaryRows = ecoTableRowsState.labor.salary;
    const groups = laborSalaryRowGroups(salaryRows);
    let globalIdx = 0;
    const trTot = document.createElement("tr");
    trTot.setAttribute("data-eco-labor-total", "salary");
    const refreshTotals = () => refreshLaborSalaryTotals(trTot);
    groups.forEach((g) => {
      for (let k = 0; k < g.len; k++) {
        const i = g.start + k;
        const row = salaryRows[i];
        const costMm = laborRowCostMm(row);
        const sal = ecoParseNum(row.labor_mm) * ecoParseNum(costMm);
        const tr = document.createElement("tr");
        const numCell = `<td class="eco-cell-muted">${globalIdx + 1}</td>`;
        const workCell =
          k === 0
            ? `<td class="eco-cell-yellow" rowspan="${g.len}"><input type="text" data-eco-labor="work" value="${escHtml(row.work)}" autocomplete="off" /></td>`
            : "";
        tr.innerHTML =
          numCell +
          workCell +
          `<td class="eco-cell-yellow"><input type="text" data-eco-labor="worker" value="${escHtml(row.worker)}" autocomplete="off" /></td>
        <td class="eco-cell-yellow"><input type="text" data-eco-labor="labor_mm" value="${escHtml(row.labor_mm)}" autocomplete="off" /></td>
        <td class="eco-cell-calc"><input type="text" data-eco-labor="cost_mm" readonly tabindex="-1" value="${escHtml(ecoNormDisplayForCell("руб.", costMm))}" autocomplete="off" title="Из норматива: среднемесячная заработная плата основных работников" /></td>
        <td class="eco-cell-calc"><input type="text" data-eco-labor="zp" readonly tabindex="-1" value="${escHtml(ecoFormatMoney(sal))}" /></td>
        <td><input type="text" data-eco-labor="note" value="${escHtml(row.note)}" autocomplete="off" /></td>
        <td></td>`;
        const del = document.createElement("button");
        del.type = "button";
        del.textContent = "×";
        del.style.cssText =
          "background:none;border:none;cursor:pointer;padding:8px;color:rgba(247,248,251,0.5);";
        del.addEventListener("click", () => {
          const salRows = ecoTableRowsState.labor.salary;
          const doomed = salRows[i];
          const next = salRows[i + 1];
          const headHasWork = !!(doomed.work || "").trim();
          const nextIsContinuation = next && !(next.work || "").trim();
          if (headHasWork && nextIsContinuation) {
            salRows[i + 1] = { ...next, work: doomed.work };
          }
          salRows.splice(i, 1);
          rr();
        });
        tr.lastElementChild.appendChild(del);
        b1.appendChild(tr);
        bindLaborSalaryRow(tr, i, refreshTotals);
        globalIdx++;
      }
    });
    const totSal = salaryRows.reduce(
      (a, r) => a + ecoParseNum(r.labor_mm) * ecoParseNum(laborRowCostMm(r)),
      0
    );
    trTot.innerHTML = `<td colspan="2" class="eco-cell-strong">ИТОГО</td><td class="eco-cell-strong eco-labor-total-x" aria-hidden="true">×</td><td colspan="2"></td><td class="eco-cell-strong" data-eco-labor-total-val>${escHtml(ecoFormatMoney(totSal))}</td><td colspan="2"></td>`;
    b1.appendChild(trTot);
    t1.appendChild(h1);
    t1.appendChild(b1);
    sec1.appendChild(t1);
    const addL = document.createElement("div");
    addL.className = "eco-table-section-actions";
    const bl = document.createElement("button");
    bl.type = "button";
    bl.className = "secondary-btn";
    bl.textContent = "+ Добавить строку";
    bl.addEventListener("click", () => {
      ecoTableRowsState.labor.salary.push(emptyLaborSalaryRow());
      rr();
    });
    addL.appendChild(bl);
    sec1.appendChild(addL);
    const fn1 = document.createElement("div");
    fn1.className = "eco-norms-footnote";
    fn1.innerHTML =
      "¹ К основным работникам относятся основные производственные рабочие, инженерно-технические и другие категории работников, непосредственно участвующие в процессе производства продукции, согласно порядку определения состава затрат, включаемых в цену продукции.<br><br>" +
      "² Указывается используемая единица измерения трудоёмкости: нормо-час / человеко-час / человеко-день / человеко-месяц.";
    sec1.appendChild(fn1);
    mount.appendChild(sec1);
  }
  function refreshServicesTotals(trT) {
    if (!trT) return;
    const rows = ecoTableRowsState.services || [];
    const sumP = rows.reduce((a, r) => a + ecoParseNum(r.price), 0);
    const sumN = rows.reduce((a, r) => a + ecoForm7NetTotal(r.price, r.vat), 0);
    const tds = trT.children;
    if (tds[2]) tds[2].textContent = ecoFormatMoney(sumP);
    if (tds[4]) tds[4].textContent = ecoFormatMoney(sumN);
  }
  function renderEcoServicesInto(mount) {
    const rr = () => openEcoTableModal("services");
    const wrap = document.createElement("div");
    wrap.className = "eco-material-form-wrap";
    const table = document.createElement("table");
    table.className = "eco-data-table eco-materials-table";
    const thead = document.createElement("thead");
    thead.innerHTML = `
      <tr class="eco-material-head-row">
        <th style="width:44px">№ п/п</th>
        <th>Наименование работ (услуг)¹</th>
        <th style="width:88px">Цена² (руб.)</th>
        <th style="width:120px">Наличие НДС в цене за ед. измерения</th>
        <th style="width:88px">ИТОГО (руб.)</th>
        <th>обоснование цены работ (услуг) первичные документы (номер и дата договора, счета, иное)</th>
        <th>наименование сторонней организации</th>
        <th class="eco-material-actions-head"></th>
      </tr>`;
    const tbody = document.createElement("tbody");
    const rows = ecoTableRowsState.services || [];
    const trT = document.createElement("tr");
    trT.setAttribute("data-eco-services-total", "1");
    const refreshTotals = () => refreshServicesTotals(trT);
    rows.forEach((row, i) => {
      const net = ecoForm7NetTotal(row.price, row.vat);
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td class="eco-cell-muted">${i + 1}</td>
        <td class="eco-cell-yellow"><input type="text" data-eco-service="name" value="${escHtml(row.name)}" autocomplete="off" /></td>
        <td class="eco-cell-yellow"><input type="text" data-eco-service="price" value="${escHtml(row.price)}" autocomplete="off" /></td>
        <td class="eco-cell-vat">
          <select class="eco-vat-select">
            <option value="без НДС" ${row.vat === "с НДС" ? "" : "selected"}>без НДС</option>
            <option value="с НДС" ${row.vat === "с НДС" ? "selected" : ""}>с НДС</option>
          </select>
        </td>
        <td class="eco-cell-calc"><input type="text" data-eco-service="total" readonly tabindex="-1" value="${escHtml(ecoFormatMoney(net))}" /></td>
        <td class="eco-cell-green"><input type="text" data-eco-service="docs" value="${escHtml(row.docs)}" placeholder="после анализа" autocomplete="off" /></td>
        <td class="eco-cell-green"><input type="text" data-eco-service="org" value="${escHtml(row.org)}" placeholder="после анализа" autocomplete="off" /></td>
        <td></td>`;
      const inpN = tr.querySelector('[data-eco-service="name"]');
      const inpP = tr.querySelector('[data-eco-service="price"]');
      const inpTot = tr.querySelector('[data-eco-service="total"]');
      const inpDoc = tr.querySelector('[data-eco-service="docs"]');
      const inpOrg = tr.querySelector('[data-eco-service="org"]');
      const sel = tr.querySelector("select");
      const syncRow = () => {
        row.name = inpN?.value || "";
        row.price = inpP?.value || "";
        row.vat = sel?.value || "без НДС";
        row.docs = inpDoc?.value || "";
        row.org = inpOrg?.value || "";
        if (inpTot) inpTot.value = ecoFormatMoney(ecoForm7NetTotal(row.price, row.vat));
        refreshTotals();
      };
      inpN?.addEventListener("input", syncRow);
      inpP?.addEventListener("input", syncRow);
      sel?.addEventListener("change", syncRow);
      inpDoc?.addEventListener("input", syncRow);
      inpOrg?.addEventListener("input", syncRow);
      const del = document.createElement("button");
      del.type = "button";
      del.textContent = "×";
      del.style.cssText =
        "background:none;border:none;cursor:pointer;padding:8px;color:rgba(247,248,251,0.5);";
      del.addEventListener("click", () => {
        ecoTableRowsState.services.splice(i, 1);
        rr();
        updateEcoTableCount("services");
      });
      tr.lastElementChild.appendChild(del);
      tbody.appendChild(tr);
    });
    const sumP = rows.reduce((a, r) => a + ecoParseNum(r.price), 0);
    const sumN = rows.reduce((a, r) => a + ecoForm7NetTotal(r.price, r.vat), 0);
    trT.innerHTML = `<td colspan="2" class="eco-cell-strong">ИТОГО</td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(sumP))}</td><td></td><td class="eco-cell-strong">${escHtml(ecoFormatMoney(sumN))}</td><td colspan="3"></td>`;
    tbody.appendChild(trT);
    table.appendChild(thead);
    table.appendChild(tbody);
    wrap.appendChild(table);
    mount.appendChild(wrap);
    const addRow = document.createElement("div");
    addRow.className = "eco-table-section-actions";
    const bAdd = document.createElement("button");
    bAdd.type = "button";
    bAdd.className = "secondary-btn";
    bAdd.textContent = "+ Добавить строку";
    bAdd.addEventListener("click", () => {
      ecoTableRowsState.services.push(emptyLaborForm7Row());
      rr();
      updateEcoTableCount("services");
    });
    addRow.appendChild(bAdd);
    mount.appendChild(addRow);
    const fn = document.createElement("div");
    fn.className = "eco-norms-footnote";
    fn.innerHTML =
      "¹ Представляет расчёт цен на работы (услуги) производственного характера, связанные с поставкой продукции. " +
      "² Затраты без учёта НДС; при освобождении от НДС либо иных случаях по НК РФ затраты могут указываться с НДС и обосновываются в пояснительной записке.";
    mount.appendChild(fn);
  }
  function renderEcoTableFooter(tableName) {
    const def = ECO_TABLES[tableName];
    const footer = $("ecoTableFooter");
    if (!footer || !def?.hasTotals) {
      if (footer && (!def || !def.hasTotals)) footer.innerHTML = "";
      return;
    }
    const rows = ecoTableRowsState[tableName] || [];
    footer.innerHTML = def.totalCols
      .map((col, idx) => {
        const sum = rows.reduce(
          (acc, r) =>
            acc +
            ecoParseNum(String(r[col] || "").replace(/\s/g, "").replace(",", ".")),
          0
        );
        return `<div class="eco-total-chip"><span>${escHtml(def.totalLabels[idx])}</span><strong>${sum.toLocaleString("ru-RU", { minimumFractionDigits: 2 })} ₽</strong></div>`;
      })
      .join("");
  }
  function ensureEcoTableModalOnBody() {
    const tm = $("ecoTableModal");
    if (tm && tm.parentElement !== document.body) {
      document.body.appendChild(tm);
    }
  }
  function openEcoTableModal(tableName) {
    ensureEcoTableModalOnBody();
    const tm = $("ecoTableModal");
    const titleEl = $("ecoTableTitle");
    const addBtn = $("ecoTableAddRow");
    const mount = $("ecoTableMount");
    const footer = $("ecoTableFooter");
    if (!tm || !mount || !titleEl) {
      log("Ошибка: не найдены элементы модального окна таблицы (#ecoTableModal / #ecoTableMount).");
      return;
    }
    if (footer) footer.innerHTML = "";
    mount.innerHTML = "";
    activeEcoTableName = tableName;
    try {
      if (tableName === "norms") {
        titleEl.textContent = "Нормативы и экономические показатели";
        addBtn?.classList.add("hidden");
        renderEcoNormsInto(mount);
      } else if (tableName === "materials") {
        titleEl.textContent = "Материалы и комплектующие";
        addBtn?.classList.add("hidden");
        renderEcoMaterialsInto(mount);
      } else if (tableName === "labor") {
        titleEl.textContent = "Оценка трудочасов";
        addBtn?.classList.add("hidden");
        renderEcoLaborInto(mount);
      } else if (tableName === "services") {
        titleEl.textContent = ECO_TABLES.services.title;
        addBtn?.classList.add("hidden");
        renderEcoServicesInto(mount);
      } else return;
    } catch (err) {
      log("Ошибка отрисовки таблицы: " + (err && err.message ? err.message : String(err)));
      mount.innerHTML =
        '<p style="padding:16px;color:rgba(248,113,113,0.95);font-size:13px;">Не удалось отобразить таблицу. Подробности в консоли (F12).</p>';
      console.error(err);
    }
    tm.classList.remove("hidden");
    tm.style.display = "";
    tm.setAttribute("aria-hidden", "false");
  }
  function addEcoTableRow() {
    if (activeEcoTableName !== "services") return;
    ecoTableRowsState.services.push(emptyLaborForm7Row());
    const mount = $("ecoTableMount");
    if (mount) {
      mount.innerHTML = "";
      renderEcoServicesInto(mount);
    }
    const wrap = document.querySelector("#ecoTableModal .eco-table-wrap");
    if (wrap) wrap.scrollTop = wrap.scrollHeight;
  }
  function closeEcoTableModal() {
    const tm = $("ecoTableModal");
    tm?.classList.add("hidden");
    tm?.setAttribute("aria-hidden", "true");
    activeEcoTableName = null;
  }
  function syncEnterpriseSettingsFromEcoMaterials() {
    const s1 = ecoTableRowsState?.materials?.form4?.section1 || [];
    const validRows = s1.filter(
      (r) => String(r?.name || "").trim() && String(r?.price || "").trim()
    );
    if (!validRows.length) return;
    let currentText = (enterpriseFields.material_prices_text?.value || "").trim();
    if (currentText) {
      currentText = currentText
        .split("\n")
        .filter((line) => {
          const t = line.trim();
          return t !== "1\tСталь 45\tкг\t1\t628" && t !== "Сталь 45: 628 руб/кг" && t !== "Сталь 45: 628.00 руб/кг" && t !== "Сталь ХВГ: 628 руб/кг";
        })
        .join("\n");
    }
    const newLines = [];
    let firstUserPrice = null;
    for (const r of validRows) {
      const name = String(r.name).trim();
      const price = String(r.price).trim();
      const unit = String(r.unit || "кг").trim() || "кг";
      const numPrice = parseFloat(price.replace(",", "."));
      if (!isNaN(numPrice) && numPrice > 0 && firstUserPrice === null) {
        firstUserPrice = price;
      }
      const lineStr = `${name}: ${price} руб/${unit}`;
      const lines = currentText ? currentText.split("\n") : [];
      const idx = lines.findIndex((l) => l.toLowerCase().includes(name.toLowerCase()));
      if (idx >= 0) {
        lines[idx] = lineStr;
        currentText = lines.join("\n");
      } else {
        newLines.push(lineStr);
      }
    }
    if (newLines.length > 0) {
      currentText = currentText ? `${newLines.join("\n")}\n${currentText}` : newLines.join("\n");
    }
    if (enterpriseFields.material_prices_text) {
      enterpriseFields.material_prices_text.value = currentText;
    }
    if (firstUserPrice) {
      const curDef = (enterpriseFields.default_material_price_per_kg?.value || "").trim();
      if (!curDef || curDef === "628" || curDef === "180") {
        if (enterpriseFields.default_material_price_per_kg) {
          enterpriseFields.default_material_price_per_kg.value = firstUserPrice;
        }
      }
    }
    void saveEnterpriseSettingsSilent().catch(() => {});
  }
  function saveEcoTableModal() {
    if (!activeEcoTableName) return;
    const currentName = activeEcoTableName;
    updateEcoTableCount(currentName);
    const bundle = collectEcoBundleFromDom();
    setEcoRawStorageEntry(bundle);
    void persistEconomicsWorkspaceToServer();
    if (currentName === "materials") {
      syncEnterpriseSettingsFromEcoMaterials();
    }
    const titles = {
      norms: "Нормативы и экономические показатели",
      materials: "Материалы и комплектующие",
      labor: "Оценка трудочасов",
      services: ECO_TABLES.services.title,
    };
    const msg = `Сохранено: ${titles[currentName] || currentName}`;
    log(msg);
    showToast(msg, "success");
    closeEcoTableModal();
  }
  function syncPlannedCalcFromInputs() {
    if (plannedCalcTableReadOnly) return;
    document.querySelectorAll("[data-planned-code]").forEach((el) => {
      if (!(el instanceof HTMLInputElement)) return;
      const c = el.dataset.plannedCode;
      if (c) plannedCalcState.totals[c] = plannedCalcParseCell(el.value);
    });
  }
  function getCanonicalReportText() {
    let base = (lastData?.canonical_report || "").trim();
    if (!base) {
      const fc = (lastData?.final_clean || "").trim();
      const eco = (lastData?.economics || "").trim();
      const parts = [];
      if (fc) parts.push(fc);
      else parts.push((lastBaseResultPlain || lastData?.result_plain || "").trim());
      if (eco && !/ЭКОНОМИЧЕСКИЙ\s+РАСЧ/i.test(parts.join("\n"))) {
        parts.push("ЭКОНОМИЧЕСКИЙ РАСЧЕТ\n" + eco);
      }
      base = parts.filter(Boolean).join("\n\n").trim();
    }
    return composeResultPlain(base).trim();
  }
  function getEconomicsSnapshot() {
    const s = lastData?.economics_snapshot;
    return s && typeof s === "object" ? s : null;
  }
  function formatEconomicsSnapshotNote(snapshot) {
    const rows = snapshot?.commercial_rows;
    const pureCost = snapshot?.pure_cost;
    let out = "";
    if (pureCost) {
      out += `\n\n🎯 Чистая себестоимость детали по чертежу (без накладных цеха и параметров предприятия): ${pureCost} руб.`;
    }
    if (Array.isArray(rows) && rows.length) {
      const lines = rows
        .filter((r) => Array.isArray(r) && r[2] && r[2] !== "—")
        .map((r) => `${r[0]}: ${r[2]} руб.`);
      if (lines.length) {
        out +=
          "\n\n--- Сводка единого расчёта (ТКП и плановая калькуляция) ---\n" + lines.join("\n");
      }
    }
    return out;
  }
  function buildReportForPlannedCalc() {
    return getCanonicalReportText();
  }
  function applyPlannedCalcBundleFromAi(bundle) {
    if (!bundle || typeof bundle !== "object") return;
    plannedCalcState.product_name = String(bundle.product_name || "").trim();
    plannedCalcState.calc_unit = String(bundle.calc_unit || "").trim();
    plannedCalcState.tech_docs = String(bundle.tech_docs || "").trim();
    plannedCalcState.totals = {};
    const t = bundle.totals && typeof bundle.totals === "object" ? bundle.totals : {};
    Object.assign(plannedCalcState.totals, t);
    lastPlannedCalcExportPayload = JSON.parse(JSON.stringify(bundle));
  }
  function applyPlannedCalcInputsToDom() {
    renderPlannedCalcBody(plannedCalcTableReadOnly);
  }
  function renderPlannedCalcBody(readOnlyMode) {
    const ro = !!readOnlyMode;
    plannedCalcTableReadOnly = ro;
    const tbody = $("plannedCalcBody");
    const table = $("plannedCalcTable");
    table?.classList.toggle("planned-calc-table--readonly", ro);
    if (!tbody) return;
    tbody.innerHTML = "";
    PLANNED_CALC_ROWS.forEach((def) => {
      const tr = document.createElement("tr");
      const preset =
        plannedCalcState.totals[def.code] ??
        PLANNED_PRESETS[def.code] ??
        "";
      if (def.muted) tr.classList.add("planned-row-indent-1");
      else if (def.indent === 2) tr.classList.add("planned-row-indent-2");
      else if (def.indent === 1) tr.classList.add("planned-row-indent-1");
      const muted = def.muted ? " muted" : "";
      const tdNum = document.createElement("td");
      tdNum.className = `planned-num-cell${muted}`;
      tdNum.textContent = /^\d/.test(def.code) ? def.code : "";
      const tdName = document.createElement("td");
      tdName.className = `planned-name-cell${muted}`;
      tdName.textContent = def.label;
      const tdTot = document.createElement("td");
      tdTot.className = "planned-total-cell";
      const inp = document.createElement("input");
      inp.type = "text";
      inp.dataset.plannedCode = def.code;
      inp.value = plannedCalcFormatDisplay(preset);
      inp.placeholder = "—";
      const readonlyNames = new Set(["inc1", "inc2", "inc4", "inc17"]);
      const cellRo = ro || def.muted || readonlyNames.has(def.code);
      if (cellRo) {
        tdTot.classList.add("planned-total--readonly");
        inp.readOnly = true;
        inp.tabIndex = -1;
      }
      if (!ro && !cellRo) {
        inp.addEventListener("input", () => {
          plannedCalcState.totals[def.code] = inp.value;
        });
        inp.addEventListener("blur", () => {
          const formatted = plannedCalcFormatDisplay(inp.value);
          if (formatted !== inp.value) inp.value = formatted;
          plannedCalcState.totals[def.code] = plannedCalcParseCell(inp.value);
        });
      }
      tdTot.appendChild(inp);
      tr.appendChild(tdNum);
      tr.appendChild(tdName);
      tr.appendChild(tdTot);
      tbody.appendChild(tr);
    });
  }
  function setPlannedCalcModalChrome() {
    const intro = $("plannedCalcModalIntro");
    const saveBtn = $("plannedCalcSave");
    const title = $("plannedCalcTitle");
    if (plannedCalcPreviewMode) {
      intro?.classList.remove("hidden");
      if (intro) {
        intro.textContent =
          "Предварительный просмотр: расчёт по введённым экономическим параметрам без ИИ. Итоговые данные будут в полном отчёте после анализа чертежа.";
      }
      saveBtn?.classList.add("hidden");
      if (title) title.textContent = "Плановая калькуляция затрат (предпросмотр)";
    } else {
      saveBtn?.classList.remove("hidden");
      if (title) title.textContent = "Плановая калькуляция затрат";
    }
  }
  function ensurePlannedCalcOverlayOnBody(id) {
    const el = $(id);
    if (el && el.parentElement !== document.body) {
      document.body.appendChild(el);
    }
  }
  function openPlannedCalcPreviewWarn() {
    ensurePlannedCalcOverlayOnBody("plannedCalcPreviewWarnModal");
    const m = $("plannedCalcPreviewWarnModal");
    m?.classList.remove("hidden");
    m?.setAttribute("aria-hidden", "false");
  }
  function closePlannedCalcPreviewWarn() {
    const m = $("plannedCalcPreviewWarnModal");
    m?.classList.add("hidden");
    m?.setAttribute("aria-hidden", "true");
  }
  let plannedCalcStateBeforePreview = null;
  async function confirmPlannedCalcPreviewFromEconomics() {
    closePlannedCalcPreviewWarn();
    const status = $("plannedCalcModalStatus");
    const modal = $("plannedCalcModal");
    if (!modal) return;
    plannedCalcPreviewMode = true;
    plannedCalcTableReadOnly = true;
    plannedCalcStateBeforePreview = JSON.parse(JSON.stringify(plannedCalcState));
    ensurePlannedCalcOverlayOnBody("plannedCalcModal");
    modal.classList.remove("hidden");
    modal.setAttribute("aria-hidden", "false");
    setPlannedCalcModalChrome();
    if (status) {
      status.textContent = "Рассчитываем плановую калькуляцию по введённым параметрам…";
      status.style.color = "var(--text-muted)";
    }
    try {
      const economicsParamsJson = JSON.stringify(collectEcoBundleFromDom());
      const data = await api("/api/planned-calculation/preview", {
        method: "POST",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({ economics_params: economicsParamsJson }),
      });
      if (data?.planned_calc) {
        applyPlannedCalcBundleFromAi(data.planned_calc);
        if (status) {
          status.textContent =
            "Предварительный просмотр. Суммы рассчитаны из ваших таблиц экономических параметров.";
          status.style.color = "var(--success)";
        }
      } else {
        throw new Error("Сервер не вернул planned_calc");
      }
    } catch (e) {
      if (status) {
        status.textContent = e.message || String(e);
        status.style.color = "var(--error)";
      }
      plannedCalcPreviewMode = false;
      plannedCalcTableReadOnly = false;
      plannedCalcStateBeforePreview = null;
      setPlannedCalcModalChrome();
      log("Плановая калькуляция (предпросмотр): " + (e.message || String(e)));
    }
    applyPlannedCalcInputsToDom();
  }
  async function openPlannedCalcModal() {
    const modal = $("plannedCalcModal");
    const status = $("plannedCalcModalStatus");
    const intro = $("plannedCalcModalIntro");
    if (!modal) return;
    plannedCalcPreviewMode = false;
    plannedCalcStateBeforePreview = null;
    plannedCalcTableReadOnly = false;
    lastPlannedCalcExportPayload = null;
    setPlannedCalcModalChrome();
    ensurePlannedCalcOverlayOnBody("plannedCalcModal");
    intro?.classList.add("hidden");
    modal.classList.remove("hidden");
    modal.setAttribute("aria-hidden", "false");
    if (status) {
      status.textContent = "Запрос к ИИ: извлекаем плановую калькуляцию из отчёта…";
      status.style.color = "var(--text-muted)";
    }
    applyPlannedCalcInputsToDom();
    const content = getCanonicalReportText();
    if (!content || content.trim().length < 40) {
      if (status) {
        status.textContent = "Нет текста анализа ИИ. Сначала выполните анализ чертежа.";
        status.style.color = "var(--error)";
      }
      plannedCalcTableReadOnly = false;
      renderPlannedCalcBody(false);
      return;
    }
    try {
      let economicsParamsJson = "";
      try {
        economicsParamsJson = JSON.stringify(collectEcoBundleFromDom());
      } catch (e) {
        log("Плановая калькуляция: параметры экономики не отправлены: " + String(e));
      }
      const data = await api("/api/planned-calculation/generate", {
        method: "POST",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          content,
          economics_snapshot: getEconomicsSnapshot(),
          enterprise_settings: lastData?.enterprise_settings || collectEnterpriseSettings(),
          economics_params: economicsParamsJson,
        }),
      });
      if (data?.planned_calc) {
        applyPlannedCalcBundleFromAi(data.planned_calc);
        if (data.economics_snapshot && lastData) lastData.economics_snapshot = data.economics_snapshot;
        plannedCalcTableReadOnly = true;
        intro?.classList.remove("hidden");
        if (intro) {
          intro.textContent =
            "Данные ниже сформированы из отчёта ИИ и совпадают с содержимым Excel-файла.";
        }
        if (status) {
          status.textContent =
            (data.api_usage?.summary_ru ? "Готово. " + data.api_usage.summary_ru : "Готово.") +
            " Данные только из отчёта ИИ; итоги 13, 17, 19–21 пересчитаны по формулам бланка.";
          status.style.color = "var(--success)";
        }
      } else {
        throw new Error("Сервер не вернул planned_calc");
      }
    } catch (e) {
      if (status) {
        status.textContent = e.message || String(e);
        status.style.color = "var(--error)";
      }
      plannedCalcTableReadOnly = false;
      log("Плановая калькуляция (ИИ): " + (e.message || String(e)));
    }
    applyPlannedCalcInputsToDom();
  }
  function closePlannedCalcModal() {
    const wasPreview = plannedCalcPreviewMode;
    if (wasPreview && plannedCalcStateBeforePreview) {
      plannedCalcState = plannedCalcStateBeforePreview;
      plannedCalcStateBeforePreview = null;
      lastPlannedCalcExportPayload = null;
    }
    syncPlannedCalcFromInputs();
    plannedCalcTableReadOnly = false;
    plannedCalcPreviewMode = false;
    $("plannedCalcModalIntro")?.classList.add("hidden");
    setPlannedCalcModalChrome();
    const st = $("plannedCalcModalStatus");
    if (st) st.textContent = "";
    $("plannedCalcModal")?.classList.add("hidden");
    $("plannedCalcModal")?.setAttribute("aria-hidden", "true");
    if (!wasPreview) setEcoRawStorageEntry(collectEcoBundleFromDom());
  }
  const ROUTES = { home: "/", auth: "/auth", workspace: "/workspace" };
  function normalizePath() {
    const raw = window.location.pathname || "/";
    if (raw.length > 1 && raw.endsWith("/")) return raw.slice(0, -1);
    return raw;
  }
  async function applyRoute() {
    const path = normalizePath();
    const token = getToken();
    const known = new Set(Object.values(ROUTES));
    if (!known.has(path)) {
      history.replaceState({ spa: 1 }, "", token ? ROUTES.workspace : ROUTES.auth);
      return applyRoute();
    }
    if (path === ROUTES.home) {
      history.replaceState({ spa: 1 }, "", token ? ROUTES.workspace : ROUTES.auth);
      return applyRoute();
    }
    if (path === ROUTES.auth) {
      if (token) {
        history.replaceState({ spa: 1 }, "", ROUTES.workspace);
        return applyRoute();
      }
      requireAuthScreen();
      document.title = "Вход — МГНОВЕННАЯ СМЕТА demo";
      return;
    }
    if (path === ROUTES.workspace) {
      if (!token) {
        history.replaceState({ spa: 1 }, "", ROUTES.auth);
        return applyRoute();
      }
      try {
        renderSession(await api("/api/me", { headers: authHeaders() }));
      } catch (_) {
        setToken("");
        history.replaceState({ spa: 1 }, "", ROUTES.auth);
        return applyRoute();
      }
      document.title = "Рабочая область — МГНОВЕННАЯ СМЕТА demo";
      return;
    }
    history.replaceState({ spa: 1 }, "", token ? ROUTES.workspace : ROUTES.auth);
    return applyRoute();
  }
  function getToken() {
    return localStorage.getItem(tokenKey) || "";
  }
  function setToken(token) {
    if (token) localStorage.setItem(tokenKey, token);
    else localStorage.removeItem(tokenKey);
  }
  function authHeaders(baseHeaders) {
    return { ...(baseHeaders || {}), Authorization: `Bearer ${getToken()}` };
  }
  function formatErrorDetail(detail) {
    if (detail == null) return "";
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail))
      return detail
        .map((x) => (typeof x === "object" && x && x.msg ? x.msg : String(x)))
        .filter(Boolean)
        .join("; ");
    return String(detail);
  }
  function escHtml(text) {
    if (text == null || text === "") return "";
    const map = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" };
    return String(text).replace(/[&<>"]/g, (ch) => map[ch] || ch);
  }
  function fmtTs(iso) {
    if (!iso) return "—";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return escHtml(String(iso));
    return d.toLocaleString("ru-RU");
  }
  async function api(path, options) {
    const res = await fetch(path, options);
    const raw = await res.text();
    let data = {};
    if (raw) {
      try {
        data = JSON.parse(raw);
      } catch {
        if (!res.ok) throw new Error(formatErrorDetail(raw.slice(0, 240)) || res.statusText || "Ошибка запроса");
        throw new Error(
          "Ответ сервера не удалось разобрать как JSON (возможен обрыв связи или слишком большой ответ). Обновите страницу и повторите анализ."
        );
      }
    }
    if (!res.ok)
      throw new Error(
        formatErrorDetail(data.detail) || data.error || data.error_code || res.statusText || "Ошибка запроса"
      );
    return data;
  }
  function renderClarifications(items) {
    if (!clarificationsCard || !clarificationsList) return;
    if (!items?.length) {
      clarificationsCard.classList.add("hidden");
      clarificationsList.innerHTML = "";
      return;
    }
    clarificationsList.innerHTML = items.map((q) => `<li>${escHtml(q)}</li>`).join("");
    clarificationsCard.classList.remove("hidden");
  }
  function getProjectSessionKey() {
    const f = fileInput?.files?.[0]?.name || "no_drawing";
    const cad = cadInput?.files?.[0]?.name || "no_cad";
    return `${f}::${cad}`;
  }
  function loadProjectClarifications() {
    let map = {};
    try {
      map = JSON.parse(sessionStorage.getItem(CLARIFY_STORE_KEY) || "{}");
    } catch (_) {}
    currentProjectClarifications = map[getProjectSessionKey()] || [];
  }
  function saveProjectClarifications() {
    let map = {};
    try {
      map = JSON.parse(sessionStorage.getItem(CLARIFY_STORE_KEY) || "{}");
    } catch (_) {}
    map[getProjectSessionKey()] = currentProjectClarifications.slice(-30);
    sessionStorage.setItem(CLARIFY_STORE_KEY, JSON.stringify(map));
  }
  function updateRequiredCounter() {
    if (!requiredCounter) return;
    const ok = canRunWorkspaceAnalysis();
    requiredCounter.textContent = ok
      ? "Файл чертежа или CAD добавлен — можно запускать анализ."
      : "Для запуска добавьте изображение чертежа и/или CAD (DWG).";
  }
  function setRequiredFilesLocked(locked) {
    requiredFilesLocked = !!locked;
    if (!fileInput) return;
    fileInput.disabled = requiredFilesLocked;
    fileInput.closest(".file-label")?.classList.toggle("is-disabled", requiredFilesLocked);
  }
  function stitchValidationBodyParts(validation, bodyLines) {
    const norm = (row) => {
      if (row == null) return "";
      if (typeof row === "string") return String(row).trim();
      if (typeof row === "object") {
        return String(row.text ?? row.body ?? row.content ?? row.message ?? "").trim();
      }
      return "";
    };
    const v = (validation || []).map(norm).filter(Boolean);
    const bl = (bodyLines || []).map(norm).filter(Boolean);
    return [...v, ...bl].join("\n").trim();
  }
  function extractMainReportPlain(data) {
    if (!data || typeof data !== "object") return "";
    const trim = (v) => String(v ?? "").trim();
    const pickFirst = (...vals) => {
      for (const x of vals) {
        const s = trim(x);
        if (s) return s;
      }
      return "";
    };
    const reportObj = data.report != null && typeof data.report === "object" && !Array.isArray(data.report) ? data.report : null;
    const fromReportObj = reportObj
      ? pickFirst(
          reportObj.text,
          reportObj.body,
          reportObj.result_plain,
          reportObj.result_text,
          reportObj.final_clean,
          reportObj.markdown,
        )
      : "";
    const direct = pickFirst(
      data.result_plain,
      data.result_text,
      data.final_clean,
      data.report_text,
      typeof data.report === "string" ? data.report : "",
      fromReportObj,
      data.report?.text,
      data.report?.result_plain,
      data.report?.final_clean,
      data.payload?.result_plain,
      data.payload?.result_text,
      data.payload?.final_clean,
      data.payload?.report_text,
      data.main_report,
      data.final_report,
      data.answer,
      data.output,
      data.content,
      data.ai_report,
      data.analysis_text,
    );
    if (direct) return direct;
    const stitchedLists = stitchValidationBodyParts(data.validation, data.body_lines);
    if (stitchedLists) return stitchedLists;
    const rec = data.record && typeof data.record === "object" ? data.record : null;
    if (rec) {
      const fromRec = pickFirst(rec.result_plain, rec.result_text, rec.final_clean);
      if (fromRec) return fromRec;
    }
    return trim(data.stage1_summary);
  }
  function composeResultPlain(baseResult) {
    const base = String(baseResult || "").trim();
    const parts = [base];
    if (currentProjectClarifications.length) {
      parts.push(
        "Уточнения пользователя в текущей сессии:\n" +
          currentProjectClarifications.map((item, idx) => `${idx + 1}) ${item}`).join("\n")
      );
    }
    return parts.filter(Boolean).join("\n\n");
  }
  function renderCadReportPanel() {
    const cadText = String(cadReportText || "").trim();
    if (!outCad) return;
    if (!cadText) {
      outCad.innerHTML = "";
      return;
    }
    renderFormattedResultInto(outCad, cadText, "CAD-анализ");
  }
  const CAD_CONTEXT_CLIENT_MAX_CHARS = 2 * 1024 * 1024;
  function buildFullCadContextPayload(cadData) {
    const analysis = cadData && cadData.analysis_data;
    if (!analysis || typeof analysis !== "object") return "";
    try {
      const s = JSON.stringify(analysis);
      if (s.length > CAD_CONTEXT_CLIENT_MAX_CHARS) {
        return (
          s.slice(0, CAD_CONTEXT_CLIENT_MAX_CHARS) +
          '\n\n[... CAD JSON обрезан на клиенте по лимиту CAD_CONTEXT_CLIENT_MAX_CHARS ...]'
        );
      }
      return s;
    } catch {
      return "";
    }
  }
  function renderResultWithSupplements(validation, bodyLines, baseResult) {
    let combined = composeResultPlain(baseResult).trim();
    if (!combined) combined = stitchValidationBodyParts(validation, bodyLines);
    if (!combined.trim()) {
      combined =
        "Текст отчёта не получен от сервера (пустые поля результата). Откройте вкладку «Логи» или повторите анализ.";
    }
    renderFormattedResult(combined);
    renderCadReportPanel();
    if (lastData) lastData.result_plain = combined;
  }
  function openAskAiModal(options) {
    if (typeof options?.returnToAnalyzeSetupOnCancel === "boolean") {
      askAiReturnToAnalyzeSetup = options.returnToAnalyzeSetupOnCancel;
    }
    loadProjectClarifications();
    if (!askAiModal || !askAiHistory || !askAiFields) return;
    askAiHistory.innerHTML = currentProjectClarifications.length
      ? currentProjectClarifications
          .map(
            (x, idx) =>
              `<div class="param-list-item"><div class="param-list-text">${idx + 1}. ${escHtml(x)}</div><button type="button" class="param-del-btn" data-askai-del="${idx}">Удалить</button></div>`
          )
          .join("")
      : "<span class='muted'>Пока нет сохраненных уточнений.</span>";
    askAiFields.innerHTML =
      '<div class="clarify-field"><label for="askAiInput">Новое уточнение</label><textarea id="askAiInput" placeholder="Введите уточняющий параметр"></textarea></div>';
    askAiModal.classList.remove("hidden");
    askAiModal.setAttribute("aria-hidden", "false");
  }
  function closeAskAiModal() {
    if (!askAiModal) return;
    askAiModal.classList.add("hidden");
    askAiModal.setAttribute("aria-hidden", "true");
    if (askAiReturnToAnalyzeSetup) {
      askAiReturnToAnalyzeSetup = false;
      openAnalyzeSetupModal();
    }
  }
  function openExportModal() {
    if (!exportModal) return;
    exportModal.classList.remove("hidden");
    exportModal.setAttribute("aria-hidden", "false");
  }
  function closeExportModal() {
    if (!exportModal) return;
    exportModal.classList.add("hidden");
    exportModal.setAttribute("aria-hidden", "true");
    if (exportReturnToAnalyzeSetup) {
      exportReturnToAnalyzeSetup = false;
      openAnalyzeSetupModal();
    }
  }
  function getEnterpriseFieldLabel(key) {
    const labelMap = {
      employee_fot_per_month: "ФОТ сотрудника, руб/мес",
      working_hours_per_month: "Часов в месяц",
      labor_cost_per_hour: "Нормо час, руб/час",
      default_material_price_per_kg: "Материал по умолчанию, руб/кг",
      tool_cost_per_part: "Инструмент, руб/дет",
      consumables_cost_per_part: "Расходники, руб/дет",
      overhead_percent: "Накладные (% от ФОТ), %",
      batch_size: "Партия, шт",
      material_prices_text: "Закупочные цены материалов",
      tool_database_text: "Своя база инструмента",
    };
    return labelMap[key] || key;
  }
  const ENTERPRISE_MODAL_MATERIAL_COL_COUNT = 5;
  function parseMaterialPricesTextToRows(text) {
    const raw = String(text || "").trim();
    if (!raw) return [];
    const out = [];
    for (const line of raw.split(/\r?\n/)) {
      const t = line.trim();
      if (!t) continue;
      const parts = t.includes("\t") ? line.split("\t") : line.split(";").map((c) => String(c || "").trim());
      const row = [];
      for (let i = 0; i < ENTERPRISE_MODAL_MATERIAL_COL_COUNT; i += 1) row.push((parts[i] ?? "").trim());
      out.push(row);
    }
    return out;
  }
  function renderEnterpriseMaterialTableIntoModal() {
    const body = $("enterpriseParamsMaterialBody");
    const ta = enterpriseFields.material_prices_text;
    if (!body || !ta) return;
    const rows = parseMaterialPricesTextToRows(ta.value);
    const useRows = rows.length ? rows : [new Array(ENTERPRISE_MODAL_MATERIAL_COL_COUNT).fill("")];
    body.innerHTML = useRows
      .map(
        (cells, rIdx) =>
          `<tr>${Array.from({ length: ENTERPRISE_MODAL_MATERIAL_COL_COUNT }, (_, cIdx) => {
            const val = cIdx === 0 ? String(rIdx + 1) : (cells[cIdx] ?? "");
            const ro = cIdx === 0 ? ' readonly tabindex="-1" style="text-align:center; cursor:default; background:rgba(255,255,255,0.04);"' : '';
            return `<td><input type="text" class="enterprise-params-material-cell" data-col="${cIdx}" value="${escHtml(val)}"${ro} /></td>`;
          }).join("")}</tr>`
      )
      .join("");
    wireEnterpriseMaterialInputValidation(body);
  }
  function appendEnterpriseMaterialModalRow() {
    const body = $("enterpriseParamsMaterialBody");
    if (!body) return;
    const idx = body.querySelectorAll("tr").length;
    const tr = document.createElement("tr");
    tr.innerHTML = Array.from({ length: ENTERPRISE_MODAL_MATERIAL_COL_COUNT }, (_, cIdx) => {
      const val = cIdx === 0 ? String(idx + 1) : "";
      const ro = cIdx === 0 ? ' readonly tabindex="-1" style="text-align:center; cursor:default; background:rgba(255,255,255,0.04);"' : '';
      return `<td><input type="text" class="enterprise-params-material-cell" data-col="${cIdx}" value="${escHtml(val)}"${ro} /></td>`;
    }).join("");
    body.appendChild(tr);
    wireEnterpriseMaterialInputValidation(body);
  }
  function wireEnterpriseMaterialInputValidation(container) {
    if (!container) return;
    container.querySelectorAll('input.enterprise-params-material-cell[data-col="1"]').forEach((inp) => {
      if (inp.dataset.wiredValidation) return;
      inp.dataset.wiredValidation = "true";
      inp.addEventListener("input", () => {
        inp.classList.remove("cell-duplicate-error");
      });
    });
  }
  function checkEnterpriseMaterialDuplicates() {
    const body = $("enterpriseParamsMaterialBody");
    if (!body) return [];
    const rows = Array.from(body.querySelectorAll("tr"));
    const nameMap = new Map();
    rows.forEach((tr) => {
      const inputs = tr.querySelectorAll("input.enterprise-params-material-cell");
      const nameInp = inputs[1];
      if (!nameInp) return;
      nameInp.classList.remove("cell-duplicate-error");
      const cleanName = nameInp.value.trim().toLowerCase();
      if (!cleanName) return;
      if (!nameMap.has(cleanName)) nameMap.set(cleanName, []);
      nameMap.get(cleanName).push(nameInp);
    });
    const dupes = [];
    for (const [name, list] of nameMap.entries()) {
      if (list.length > 1) {
        dupes.push(name);
        list.forEach((el) => el.classList.add("cell-duplicate-error"));
      }
    }
    return dupes;
  }
  function flushEnterpriseMaterialTableToTextarea() {
    const body = $("enterpriseParamsMaterialBody");
    const ta = enterpriseFields.material_prices_text;
    if (!body || !ta) return;
    const lines = [];
    let rowNum = 1;
    body.querySelectorAll("tr").forEach((tr) => {
      const vals = Array.from(tr.querySelectorAll("input.enterprise-params-material-cell"))
        .sort((a, b) => Number(a.getAttribute("data-col")) - Number(b.getAttribute("data-col")))
        .map((inp) => (inp.value || "").trim());
      const hasContent = vals.slice(1).some(Boolean);
      if (hasContent) {
        vals[0] = String(rowNum++);
        lines.push(vals.join("\t"));
      }
    });
    ta.value = lines.join("\n");
  }
  function openEnterpriseParamsModal() {
    if (!enterpriseParamsModal || !enterpriseParamsFields) return;
    enterpriseParamsFields.innerHTML = Object.entries(enterpriseFields)
      .filter(([key]) => key !== "material_prices_text")
      .map(([key, el]) => {
        const v = el?.value || "";
        if (el?.tagName === "TEXTAREA") {
          return `<label class="drawer-label">${getEnterpriseFieldLabel(key)}<textarea data-enterprise-key="${key}" rows="3">${escHtml(v)}</textarea></label>`;
        }
        return `<label class="drawer-label">${getEnterpriseFieldLabel(key)}<input data-enterprise-key="${key}" value="${escHtml(v)}" /></label>`;
      })
      .join("");
    renderEnterpriseMaterialTableIntoModal();
    enterpriseParamsModal.classList.remove("hidden");
    enterpriseParamsModal.setAttribute("aria-hidden", "false");
  }
  function closeEnterpriseParamsModal() {
    enterpriseParamsModal?.classList.add("hidden");
    enterpriseParamsModal?.setAttribute("aria-hidden", "true");
    if (enterpriseReturnToAnalyzeSetup) {
      enterpriseReturnToAnalyzeSetup = false;
      openAnalyzeSetupModal();
    }
  }
  function openErpIntegrationModal() {
    if (!erpIntegrationModal) return;
    void loadErpSettingsIntoForm();
    erpIntegrationModal.classList.remove("hidden");
    erpIntegrationModal.setAttribute("aria-hidden", "false");
  }
  function closeErpIntegrationModal() {
    erpIntegrationModal?.classList.add("hidden");
    erpIntegrationModal?.setAttribute("aria-hidden", "true");
    if (erpReturnToAnalyzeSetup) {
      erpReturnToAnalyzeSetup = false;
      openAnalyzeSetupModal();
    }
  }
  function applyErpFormFromApi(data) {
    const s = data?.settings || {};
    const t = $("erpIntegrationType");
    if (t) t.value = s.integration_type || "rest_api";
    const u = $("erpBaseUrl");
    if (u) u.value = s.base_url || "";
    const tn = $("erpTenant");
    if (tn) tn.value = s.tenant || "";
    const sl = $("erpServiceLogin");
    if (sl) sl.value = s.service_login || "";
    const ak = $("erpApiKey");
    if (ak) ak.value = "";
    const sc = s.import_scope || {};
    const n = $("erpScopeNom");
    if (n) n.checked = sc.nomenclature !== false;
    const st = $("erpScopeStock");
    if (st) st.checked = !!sc.stock;
    const or = $("erpScopeOrders");
    if (or) or.checked = !!sc.orders;
    const pf = $("erpPeriodFrom");
    if (pf) pf.value = s.period_from || "";
    const pt = $("erpPeriodTo");
    if (pt) pt.value = s.period_to || "";
  }
  function syncErpImportSectionVisibility() {
    const sec = $("erpImportSection");
    if (!sec) return;
    const ok =
      ($("erpTestStatus")?.dataset?.lastOk === "1") ||
      (lastErpClientSnapshot?.settings?.last_test_ok === true);
    sec.classList.toggle("hidden", !ok);
  }
  async function loadErpSettingsIntoForm() {
    const ts = $("erpTestStatus");
    if (ts) {
      ts.textContent = "";
      delete ts.dataset.lastOk;
    }
    const ist = $("erpImportStatus");
    if (ist) ist.textContent = "";
    lastErpClientSnapshot = null;
    try {
      const data = await api("/api/integrations/erp", { headers: authHeaders() });
      lastErpClientSnapshot = data;
      applyErpFormFromApi(data);
    } catch (e) {
      log("ERP: " + (e.message || String(e)));
      applyErpFormFromApi({ configured: false });
    }
    syncErpImportSectionVisibility();
  }
  function collectErpPutPayload() {
    return {
      integration_type: $("erpIntegrationType")?.value || "rest_api",
      base_url: ($("erpBaseUrl")?.value || "").trim(),
      tenant: ($("erpTenant")?.value || "").trim(),
      service_login: ($("erpServiceLogin")?.value || "").trim(),
      api_key: ($("erpApiKey")?.value || "").trim(),
      import_scope: {
        nomenclature: !!$("erpScopeNom")?.checked,
        stock: !!$("erpScopeStock")?.checked,
        orders: !!$("erpScopeOrders")?.checked,
      },
      period_from: ($("erpPeriodFrom")?.value || "").trim(),
      period_to: ($("erpPeriodTo")?.value || "").trim(),
    };
  }
  function collectErpSnapshotForAnalyze() {
    if (!lastErpClientSnapshot?.configured) return "";
    try {
      const st = lastErpClientSnapshot.settings || {};
      const safe = {
        configured: true,
        integration_type: st.integration_type,
        base_url: st.base_url,
        tenant: st.tenant,
        has_api_key: st.has_api_key,
        last_import_job_id: st.last_import_job_id,
        last_import_status: st.last_import_status,
        last_test_ok: st.last_test_ok,
      };
      return JSON.stringify({ erp: safe });
    } catch {
      return "";
    }
  }
  async function saveErpSettingsFromModal() {
    const body = collectErpPutPayload();
    if (!body.base_url || body.base_url.length < 8) {
      log("ERP: укажите корректный URL API (не короче 8 символов).");
      return;
    }
    const out = await api("/api/integrations/erp", {
      method: "PUT",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify(body),
    });
    lastErpClientSnapshot = { configured: true, settings: out.settings };
    syncErpImportSectionVisibility();
    log("Параметры ERP сохранены");
    closeErpIntegrationModal();
  }
  async function testErpConnection() {
    const ts = $("erpTestStatus");
    if (ts) {
      ts.textContent = "Проверка…";
      ts.style.color = "var(--muted)";
    }
    const body = {
      integration_type: $("erpIntegrationType")?.value || "rest_api",
      base_url: ($("erpBaseUrl")?.value || "").trim() || null,
      tenant: ($("erpTenant")?.value || "").trim() || null,
      service_login: ($("erpServiceLogin")?.value || "").trim() || null,
      api_key: ($("erpApiKey")?.value || "").trim() || null,
    };
    try {
      const data = await api("/api/integrations/erp/test", {
        method: "POST",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify(body),
      });
      if (ts) {
        ts.textContent = data.message || (data.ok ? "Подключение успешно" : "Ошибка проверки");
        ts.style.color = data.ok ? "var(--success)" : "var(--accent)";
        ts.dataset.lastOk = data.ok ? "1" : "0";
      }
      syncErpImportSectionVisibility();
      log(data.ok ? "ERP: проверка пройдена" : "ERP: проверка не прошла");
    } catch (e) {
      if (ts) {
        ts.textContent = e.message || "Ошибка запроса";
        ts.style.color = "var(--accent)";
        delete ts.dataset.lastOk;
      }
      log("ERP: " + (e.message || String(e)));
    }
  }
  let erpImportPollTimer = null;
  async function runErpImportJob() {
    const st = $("erpImportStatus");
    try {
      if (st) {
        st.textContent = "Запуск…";
        st.style.color = "var(--muted)";
      }
      const data = await api("/api/integrations/erp/import", {
        method: "POST",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({ idempotency_key: `web_${Date.now()}` }),
      });
      if (data.reused && st) st.textContent = "Повтор предыдущего запроса…";
      pollErpImportStatus(data.job_id);
    } catch (e) {
      if (st) {
        st.textContent = e.message || "Ошибка";
        st.style.color = "var(--accent)";
      }
      log("ERP импорт: " + (e.message || String(e)));
    }
  }
  function pollErpImportStatus(jobId) {
    if (erpImportPollTimer) clearInterval(erpImportPollTimer);
    let ticks = 0;
    erpImportPollTimer = setInterval(async () => {
      ticks += 1;
      const rowStatus = $("erpImportStatus");
      try {
        const res = await api(`/api/integrations/erp/import/${encodeURIComponent(jobId)}`, {
          headers: authHeaders(),
        });
        const job = res.job || {};
        if (job.status === "completed") {
          clearInterval(erpImportPollTimer);
          erpImportPollTimer = null;
          const rows = job.rows_imported ?? "?";
          if (rowStatus) {
            rowStatus.textContent = `Готово: импортировано записей ≈ ${rows}`;
            rowStatus.style.color = "var(--success)";
          }
          log(`ERP: импорт завершён (${rows} записей)`);
          try {
            const snap = await api("/api/integrations/erp", { headers: authHeaders() });
            lastErpClientSnapshot = snap;
          } catch (_) {}
        } else if (job.status === "running") {
          if (rowStatus) rowStatus.textContent = "Импорт выполняется…";
        }
      } catch (e) {
        clearInterval(erpImportPollTimer);
        erpImportPollTimer = null;
        if (rowStatus) {
          rowStatus.textContent = e.message || "Ошибка статуса";
          rowStatus.style.color = "var(--accent)";
        }
      }
      if (ticks > 120) {
        clearInterval(erpImportPollTimer);
        erpImportPollTimer = null;
        if (rowStatus) rowStatus.textContent = "Превышено время ожидания статуса";
      }
    }, 500);
  }
  function stopCadBridgePoll() {
    if (cadBridgePollTimer) {
      clearInterval(cadBridgePollTimer);
      cadBridgePollTimer = null;
    }
  }
  async function initCadBridgeSession() {
    activeCadBridgeId = null;
    cadBridgeCarrier = null;
    cadBridgeReportReady = false;
    const statusEl = $("cadBridgeStatus");
    if (statusEl) {
      statusEl.textContent = "Создание сессии обмена…";
      statusEl.style.color = "var(--muted)";
    }
    try {
      const data = await api("/api/cad-bridge/init", { method: "POST", headers: authHeaders() });
      activeCadBridgeId = data.bridge_id;
      cadBridgeCarrier = data.carrier;
      if (statusEl) {
        statusEl.textContent =
          "Ожидание данных от CAD: скачайте файл-переносчик и после анализа в SolidWorks загрузите файл результата.";
        statusEl.style.color = "var(--muted)";
      }
      startCadBridgePoll();
    } catch (e) {
      if (statusEl) {
        statusEl.textContent = e.message || "Не удалось создать сессию";
        statusEl.style.color = "var(--accent)";
      }
      log("CAD-мост: " + (e.message || String(e)));
    }
  }
  function startCadBridgePoll() {
    stopCadBridgePoll();
    const tick = async () => {
      const statusEl = $("cadBridgeStatus");
      if (!activeCadBridgeId) return;
      try {
        const st = await api(`/api/cad-bridge/${encodeURIComponent(activeCadBridgeId)}/status`, {
          headers: authHeaders(),
        });
        if (st.state === "pending") {
          if (statusEl) {
            statusEl.textContent = "Ожидание файла результата от CAD (данные ещё не получены)…";
            statusEl.style.color = "var(--muted)";
          }
        } else if (st.state === "completed") {
          stopCadBridgePoll();
          if (statusEl) {
            statusEl.textContent = st.message || "Готово: данные от CAD получены.";
            statusEl.style.color = "var(--success)";
          }
          if (st.report_text) {
            cadReportText = st.report_text;
            cadBridgeReportReady = true;
            log("CAD: текст отчёта получен через файл-переносчик.");
            renderCadReportPanel();
            syncAnalyzeButton(false);
          }
        }
      } catch (e) {
        if (statusEl) {
          statusEl.textContent = e.message || "Ошибка статуса";
          statusEl.style.color = "var(--accent)";
        }
      }
    };
    cadBridgePollTimer = setInterval(tick, 1500);
    void tick();
  }
  function downloadCadBridgeFile() {
    if (!cadBridgeCarrier || !activeCadBridgeId) {
      log("Сначала дождитесь создания сессии обмена.");
      return;
    }
    const raw = `${JSON.stringify(cadBridgeCarrier, null, 2)}\n`;
    const blob = new Blob([raw], { type: "application/json;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `SE_CAD_bridge_${activeCadBridgeId}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    log("Файл-переносчик CAD скачан (UTF-8, JSON).");
  }
  async function submitCadBridgeResultFile(file) {
    if (!activeCadBridgeId || !file) return;
    const text = await file.text();
    let report_text = text.trim();
    try {
      const j = JSON.parse(text);
      if (j && typeof j.report_text === "string") report_text = j.report_text.trim();
    } catch (_) {}
    if (!report_text) {
      log("CAD: в файле нет данных для report_text.");
      return;
    }
    await api(`/api/cad-bridge/${encodeURIComponent(activeCadBridgeId)}/submit`, {
      method: "POST",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({ report_text }),
    });
    log("Файл результата CAD отправлен на сервер.");
    const inp = $("cadBridgeResultInput");
    if (inp) inp.value = "";
    try {
      const st = await api(`/api/cad-bridge/${encodeURIComponent(activeCadBridgeId)}/status`, {
        headers: authHeaders(),
      });
      if (st.state === "completed") {
        stopCadBridgePoll();
        if (st.report_text) {
          cadReportText = st.report_text;
          cadBridgeReportReady = true;
          renderCadReportPanel();
          syncAnalyzeButton(false);
        }
      }
    } catch (_) {}
  }
  function wireEconomicsTableButtons() {
    const root = document.getElementById("economicsParamsModal");
    if (!root) return;
    root.querySelectorAll("button[data-table]").forEach((btn) => {
      if (!(btn instanceof HTMLButtonElement)) return;
      btn.onclick = (e) => {
        e.preventDefault();
        const name = btn.getAttribute("data-table");
        if (name) openEcoTableModal(name);
      };
    });
  }
  let economicsBackdropCloseBound = false;
  function bindEconomicsBackdropCloseOnce() {
    const eco = document.getElementById("economicsParamsModal");
    if (!eco || economicsBackdropCloseBound) return;
    economicsBackdropCloseBound = true;
    eco.addEventListener("click", (event) => {
      if (!eco.classList.contains("hidden") && event.target === eco) closeEconomicsParamsModal();
    });
  }
  function openEconomicsParamsModal() {
    loadEcoStateForCurrentProject();
    const ecoShell = document.getElementById("economicsParamsModal");
    if (ecoShell) { ecoShell.style.display = ''; ecoShell.classList.remove('hidden'); }
    ecoShell?.setAttribute("aria-hidden", "false");
    wireEconomicsTableButtons();
  }
  function showToast(message, type = "success") {
    let container = document.getElementById("appToastContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "appToastContainer";
      container.className = "app-toast-container";
      document.body.appendChild(container);
    }
    const toast = document.createElement("div");
    toast.className = `app-toast app-toast--${type}`;
    const icon = type === "success" 
      ? '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>'
      : '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>';
    toast.innerHTML = `<span class="app-toast-icon">${icon}</span><span class="app-toast-text">${message}</span>`;
    container.appendChild(toast);
    requestAnimationFrame(() => {
      toast.classList.add("app-toast--visible");
    });
    setTimeout(() => {
      toast.classList.remove("app-toast--visible");
      setTimeout(() => toast.remove(), 320);
    }, 3200);
  }
  function closeEconomicsParamsModal(saveOnClose = false) {
    try {
      closeEcoTableModal();
    } catch (_) {}
    if (saveOnClose) {
      try {
        const bundle = collectEcoBundleFromDom();
        setEcoRawStorageEntry(bundle);
        void persistEconomicsWorkspaceToServer();
        syncEnterpriseSettingsFromEcoMaterials();
        saveActiveTemplateOverride();
      } catch (err) {
        console.warn("Ошибка при сохранении экономических параметров:", err);
      }
    }
    try {
      const ecoShell = document.getElementById("economicsParamsModal");
      if (ecoShell) {
        ecoShell.classList.add('hidden'); ecoShell.style.display = 'none';
        ecoShell.setAttribute("aria-hidden", "true");
      }
    } finally {
          if (returnToCreateTemplateModal) {
      returnToCreateTemplateModal = false;
      try { openCreateParamTemplateModal(); } catch (_) {}
    }
      if (economicsReturnToAnalyzeSetup) {
        economicsReturnToAnalyzeSetup = false;
        try {
          openAnalyzeSetupModal();
        } catch (_) {}
      }
    }
  }
  function renderAnalyzeSetupAttachedRow(listEl, emptyHintEl, file, onRemove, removeDisabled) {
    if (!listEl || !emptyHintEl) return;
    listEl.innerHTML = "";
    if (!file) {
      listEl.classList.add("hidden");
      emptyHintEl.classList.add("hidden");
      return;
    }
    emptyHintEl.classList.add("hidden");
    listEl.classList.remove("hidden");
    const li = document.createElement("li");
    li.className = "analyze-setup-attached-item";
    const nameSpan = document.createElement("span");
    nameSpan.className = "analyze-setup-attached-name";
    nameSpan.textContent = file.name;
    nameSpan.title = file.name;
    const rm = document.createElement("button");
    rm.type = "button";
    rm.className = "analyze-setup-attached-remove";
    rm.setAttribute("aria-label", removeDisabled ? "Удаление недоступно" : "Удалить файл");
    rm.disabled = !!removeDisabled;
    rm.title = removeDisabled ? "Смена чертежа недоступна до пересборки отчёта" : "Удалить файл";
    rm.innerHTML =
      '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M18 6L6 18M6 6l12 12"/></svg>';
    rm.addEventListener("click", () => {
      if (rm.disabled) return;
      onRemove();
    });
    li.append(nameSpan, rm);
    listEl.appendChild(li);
  }
  function syncWorkspaceStatusAfterFilesChanged() {
    const hasDrawing = !!fileInput?.files?.length;
    const hasCadFile = !!cadInput?.files?.length;
    const hasCadBridge = hasCadBridgeAnalyzeContext();
    const dName = fileInput?.files?.[0]?.name;
    const cName = cadInput?.files?.[0]?.name;
    if (!hasDrawing && !hasCadFile && !hasCadBridge) {
      statusEl.textContent =
        "Выберите файл изображения чертежа или добавьте CAD — технологическая карта не нужна.";
      return;
    }
    if (hasDrawing && dName) {
      statusEl.textContent = `Чертёж: ${dName} — можно запускать анализ (при желании добавьте DWG в параметрах ниже).`;
      return;
    }
    if (hasCadFile && cName) {
      statusEl.textContent = `CAD-файл: ${cName} — нажмите анализ.`;
      return;
    }
    if (hasCadBridge) {
      statusEl.textContent =
        "Добавьте изображение чертежа и при необходимости CAD (DWG). Технологическая карта не обязательна.";
    }
  }
  function removeAttachedDrawingFile() {
    if (requiredFilesLocked || !fileInput) return;
    fileInput.value = "";
    hideDrawingPreviews();
    syncAnalyzeButton(false);
    syncAnalyzeSetupStatus();
    syncAnalyzeSetupDeferredReveal();
    updateRequiredCounter();
    syncSetupPreviewFromWorkspace();
    syncWorkspaceStatusAfterFilesChanged();
    loadProjectClarifications();
    blurSetupFilePickButtons();
  }
  function removeAttachedCadFile() {
    if (!cadInput) return;
    cadInput.value = "";
    syncAnalyzeButton(false);
    syncAnalyzeSetupStatus();
    syncAnalyzeSetupDeferredReveal();
    updateRequiredCounter();
    loadProjectClarifications();
    blurSetupFilePickButtons();
    syncWorkspaceStatusAfterFilesChanged();
  }
  function syncAnalyzeSetupStatus() {
    const drawingFile = fileInput?.files?.[0] ?? null;
    const cadFile = cadInput?.files?.[0] ?? null;
    if (setupDrawingBtn) {
      setupDrawingBtn.textContent = drawingFile ? DRAWING_BTN_LABEL_ATTACHED : DRAWING_BTN_LABEL_EMPTY;
    }
    if (assemblyMainFileName) {
      assemblyMainFileName.textContent = drawingFile ? drawingFile.name : "Не выбран";
    }
    renderAnalyzeSetupAttachedRow(
      setupDrawingAttachedList,
      setupDrawingEmptyHint,
      drawingFile,
      removeAttachedDrawingFile,
      requiredFilesLocked
    );
    renderAnalyzeSetupAttachedRow(setupCadAttachedList, setupCadEmptyHint, cadFile, removeAttachedCadFile, false);
  }
  function blurSetupFilePickButtons() {
    [setupDrawingBtn, setupCadBtn].forEach((btn) => {
      if (btn && document.activeElement === btn) btn.blur();
    });
  }
  function suppressAnalyzeSetupTooltipHost(host) {
    host?.classList.add("analyze-setup-tooltip-host--suppress");
  }
  function releaseAnalyzeSetupTooltipHost(host) {
    host?.classList.remove("analyze-setup-tooltip-host--suppress");
  }
  function beginAnalyzeSetupUiAnimating(ms = ANALYZE_SETUP_UI_ANIM_MS) {
    const shell = $("analyzeSetupShell");
    if (!shell) return;
    shell.classList.add("analyze-setup-shell--ui-animating");
    clearTimeout(analyzeSetupUiAnimTimer);
    analyzeSetupUiAnimTimer = window.setTimeout(() => {
      analyzeSetupUiAnimTimer = null;
      shell.classList.remove("analyze-setup-shell--ui-animating");
    }, ms);
  }
  function bindAnalyzeSetupTooltipHosts() {
    const root = document.querySelector(".workspace-analyze-setup-root");
    if (!root) return;
    root.querySelectorAll(".analyze-setup-tooltip-host--narrow").forEach((host) => {
      if (host.dataset.tooltipBound === "1") return;
      host.dataset.tooltipBound = "1";
      const btn = host.querySelector("button");
      if (!btn) return;
      const suppress = () => suppressAnalyzeSetupTooltipHost(host);
      const release = () => releaseAnalyzeSetupTooltipHost(host);
      btn.addEventListener("pointerdown", suppress);
      btn.addEventListener("click", () => {
        btn.blur();
        suppress();
      });
      host.addEventListener("mouseleave", release);
    });
  }
  function applyAnalyzeSetupDeferredOpen(open) {
    const deferred = $("analyzeSetupDeferred");
    const shell = $("analyzeSetupShell");
    const inner = deferred?.querySelector(".analyze-setup-deferred-inner");
    if (!deferred || !shell) return;
    deferred.classList.toggle("analyze-setup-deferred--open", open);
    deferred.setAttribute("aria-hidden", open ? "false" : "true");
    shell.classList.toggle("analyze-setup-shell--setup-expanded", open);
    if (inner) {
      if (open) inner.removeAttribute("inert");
      else inner.setAttribute("inert", "");
    }
  }
  function applyTourAnalyzeSetupAttachedDemo(on) {
    tourAnalyzeSetupDemoAttached = !!on;
    const shell = $("analyzeSetupShell");
    if (!shell) return;
    if (on) {
      shell.classList.remove("analyze-setup-shell--drawing-wait", "analyze-setup-shell--drawing-hero-out");
      shell.classList.add("analyze-setup-shell--expanded", "analyze-setup-shell--tour-drawing-attached");
      setAnalyzePrimaryHero(false);
      analyzeSetupPrimary?.classList.remove("analyze-setup-primary--enter-animate");
      applyAnalyzeSetupDeferredOpen(true);
      return;
    }
    shell.classList.remove(
      "analyze-setup-shell--tour-drawing-attached",
      "analyze-setup-shell--expanded",
      "analyze-setup-shell--setup-expanded",
      "analyze-setup-shell--drawing-hero-out",
    );
    shell.classList.add("analyze-setup-shell--drawing-wait");
    setAnalyzePrimaryHero(true);
    applyAnalyzeSetupDeferredOpen(false);
  }
  function setTourOverlayAboveModals(on) {
    tourOverlay?.classList.toggle("tour-overlay--above-modals", !!on);
  }
  function getTourSteps() {
    return [
      {
        key: "top",
        title: "Верхняя панель",
        body:
          "Это верхняя панель сервиса: бренд, статус подключения и лимит запусков.",
        target: () => document.querySelector(".workspace-head"),
        before: () => {
          closeUserProfileModal();
          setTourOverlayAboveModals(false);
          openAnalyzeSetupModal({ lockRequired: false });
        },
      },
      {
        key: "user-chip",
        title: "Имя пользователя",
        body:
          "Справа в шапке — кнопка с именем вошедшего специалиста.\nПо нажатию открывается личный кабинет. Нажмите «Далее», чтобы увидеть его.",
        target: () => $("workspaceUserName"),
        before: () => {
          closeUserProfileModal();
          setTourOverlayAboveModals(false);
          closeExportModal();
          openAnalyzeSetupModal({ lockRequired: false });
        },
      },
      {
        key: "user-profile",
        title: "Личный кабинет",
        body:
          "Здесь отображаются данные пользователя: ФИО, организация, роль и сводная статистика по анализам.\nВ демо-режиме поля заполнены примером.",
        target: () =>
          document.querySelector(".user-profile-modal-dialog") ||
          document.querySelector(".user-profile-modal-surface"),
        before: () => {
          closeExportModal();
          if (lastSessionPayload) renderDashboard(lastSessionPayload);
          openUserProfileModal();
          setTourOverlayAboveModals(true);
        },
        leave: () => {
          closeUserProfileModal();
          setTourOverlayAboveModals(false);
        },
        spotlightDelayMs: 120,
      },
      {
        key: "left",
        title: "Левая панель",
        body:
          "Слева — навигация и вспомогательные функции.\nОтсюда открываются история версий, поддержка и (для админа) учётные записи.",
        target: () => document.querySelector(".workspace-sidebar-shell") || $("workspaceTools"),
        before: () => {
          closeUserProfileModal();
          setTourOverlayAboveModals(false);
          if (workspaceTools?.classList.contains("collapsed")) workspaceTools?.classList.remove("collapsed");
          workspaceBody?.classList.remove("tools-collapsed");
          if (workspaceToolsToggle) {
            workspaceToolsToggle.textContent = "‹";
            workspaceToolsToggle.setAttribute("aria-expanded", "true");
          }
        },
        spotlightDelayMs: 320,
      },
      {
        key: "attach",
        title: "Прикрепление чертежа и импорт",
        body:
          "Главный шаг — прикрепить файл чертежа.\nПосле выбора файла интерфейс раскрывается и появляются дополнительные источники: параметры предприятия, экономика, ERP и CAD.",
        target: () => {
          const reset = document.querySelector(".analyze-setup-reset-strip");
          const deferred = $("analyzeSetupDeferred");
          return [reset, deferred].filter(Boolean);
        },
        before: () => {
          openAnalyzeSetupModal({ lockRequired: false });
          applyTourAnalyzeSetupAttachedDemo(true);
        },
        spotlightPad: 18,
        spotlightDelayMs: 580,
      },
      {
        key: "preview",
        title: "Предпросмотр",
        body:
          "Справа — предпросмотр чертежа.\nМожно приближать, отдалять и перемещать изображение, чтобы сверить выводы с исходным документом.",
        target: () => $("setupPreviewWrap") || $("setupPreviewImg"),
        before: () => {
          openAnalyzeSetupModal({ lockRequired: false });
          applyTourAnalyzeSetupAttachedDemo(true);
        },
      },
      {
        key: "analysis",
        title: "Запуск и завершение анализа",
        body:
          "Далее сервис показывает прогресс выполнения и собирает результат по вкладкам.\nВ обучении мы включим режим «анализ запущен» и затем — «анализ завершён».",
        target: () => $("analysisProgress") || $("flowSteps"),
        before: () => {
          applyTourAnalyzeSetupAttachedDemo(false);
          closeAnalyzeSetupModal();
          syncAnalysisPanelAppearance("running");
          initWorkspaceAnalysisSteps(false, true);
          setBusy(true);
          bumpWorkspaceProgress();
          tourTimers.push(
            window.setTimeout(() => {
              bumpWorkspaceProgress();
            }, 650),
          );
          tourTimers.push(
            window.setTimeout(() => {
              bumpWorkspaceProgress();
              setBusy(false, "success");
            }, 1350),
          );
        },
      },
      {
        key: "after",
        title: "Экран после анализа",
        body:
          "После анализа доступны вкладки отчёта и действия: уточнения, пересборка, экспорт.\nЗдесь же находится предпросмотр и результаты ИИ.",
        target: () => $("btnExportCenter") || $("btnAskAi") || $("workspaceAnalysisShell") || document.querySelector(".workspace-analysis-shell"),
      },
      {
        key: "export",
        title: "Выбор формата экспорта",
        body:
          "По кнопке «Экспорт» открывается окно выбора формата.\nЗдесь можно выгрузить отчёт в Word, Excel, ТКП, плановую калькуляцию и другие форматы.",
        target: () => document.querySelector("#exportModal .export-dialog"),
        before: () => {
          openExportModal();
          setTourOverlayAboveModals(true);
        },
        leave: () => {
          closeExportModal();
          setTourOverlayAboveModals(false);
        },
        spotlightDelayMs: 120,
      },
      {
        key: "finish",
        title: "Завершение обучения",
        body:
          "Обучение завершено.\nСейчас мы вернёмся в режим, когда анализ ещё не запускался.",
        target: () => $("setupDrawingBtn") || $("analyzeSetupShell"),
        before: () => {
          closeExportModal();
          setTourOverlayAboveModals(false);
          openAnalyzeSetupModal({ lockRequired: false });
          applyTourAnalyzeSetupAttachedDemo(false);
        },
        after: () => {
          try {
            $("setupResetAllParamsBtn")?.click();
          } catch (_) {}
          openAnalyzeSetupModal({ lockRequired: false });
        },
      },
    ];
  }
  function showTourStep(idx) {
    const steps = getTourSteps();
    const step = steps[idx];
    if (!step) return;
    clearTourTimers();
    if (tourPrevIndex >= 0 && tourPrevIndex !== idx) {
      steps[tourPrevIndex]?.leave?.();
    }
    tourPrevIndex = idx;
    tourIndex = idx;
    step.before?.();
    setTourCopy(step, idx, steps.length);
    const el = step.target?.();
    if (el) scrollIntoViewIfNeeded(el);
    const updateSpotlight = () => {
      const el2 = step.target?.();
      setSpotlightToElement(el2, step.spotlightPad ?? 10);
    };
    window.requestAnimationFrame(() => {
      window.requestAnimationFrame(updateSpotlight);
    });
    if (step.spotlightDelayMs) {
      tourTimers.push(window.setTimeout(updateSpotlight, step.spotlightDelayMs));
    }
  }
  function startTour() {
    tourActive = true;
    tourIndex = 0;
    tourPrevIndex = -1;
    openTourOverlay();
    showTourStep(0);
  }
  function stopTour() {
    if (tourActive && tourPrevIndex >= 0) {
      getTourSteps()[tourPrevIndex]?.leave?.();
    }
    tourActive = false;
    tourPrevIndex = -1;
    applyTourAnalyzeSetupAttachedDemo(false);
    clearTourTimers();
    closeExportModal();
    closeUserProfileModal();
    setTourOverlayAboveModals(false);
    closeTourOverlay();
  }
  function setAnalyzePrimaryHero(on) {
    analyzeSetupPrimary?.classList.toggle("analyze-setup-primary--hero", !!on);
  }
  function syncAnalyzeSetupDeferredReveal() {
    const deferred = $("analyzeSetupDeferred");
    const shell = $("analyzeSetupShell");
    if (!deferred) return;
    if (tourAnalyzeSetupDemoAttached) {
      applyTourAnalyzeSetupAttachedDemo(true);
      return;
    }
    const hasDrawing = !!fileInput?.files?.length;
    const show = analyzeSetupRequiredLocked || hasDrawing;
    const reduceMotion =
      typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    clearTimeout(analyzeSetupDeferredOpenTimer);
    analyzeSetupDeferredOpenTimer = null;
    clearTimeout(analyzeSetupHeroOutTimer);
    analyzeSetupHeroOutTimer = null;
    const syncShellSetupPhase = () => {
      if (!shell) return;
      if (!show) {
        shell.classList.remove("analyze-setup-shell--expanded");
        shell.classList.add("analyze-setup-shell--drawing-wait");
      } else {
        shell.classList.add("analyze-setup-shell--expanded");
        shell.classList.remove("analyze-setup-shell--drawing-wait");
      }
    };
    if (!show) {
      shell?.classList.remove("analyze-setup-shell--drawing-hero-out");
      applyAnalyzeSetupDeferredOpen(false);
      setAnalyzePrimaryHero(true);
      syncShellSetupPhase();
      analyzeSetupPrimary?.classList.remove("analyze-setup-primary--enter-animate");
      return;
    }
    const wasDrawingWait = !!shell?.classList?.contains("analyze-setup-shell--drawing-wait");
    if (show && wasDrawingWait) {
      beginAnalyzeSetupUiAnimating();
    }
    const runRevealAfterHeroOut = () => {
      shell?.classList.remove("analyze-setup-shell--drawing-hero-out");
      requestAnimationFrame(() => {
        const hadHero = !!analyzeSetupPrimary?.classList.contains("analyze-setup-primary--hero");
        setAnalyzePrimaryHero(false);
        syncShellSetupPhase();
        if (!reduceMotion && hadHero) {
          const onPrimaryEnterDone = (e) => {
            if (e.animationName !== "analyzeSetupPrimaryReveal") return;
            analyzeSetupPrimary?.classList.remove("analyze-setup-primary--enter-animate");
            analyzeSetupPrimary?.removeEventListener("animationend", onPrimaryEnterDone);
          };
          analyzeSetupPrimary?.classList.add("analyze-setup-primary--enter-animate");
          analyzeSetupPrimary?.addEventListener("animationend", onPrimaryEnterDone);
        }
        if (reduceMotion) {
          applyAnalyzeSetupDeferredOpen(true);
          return;
        }
        analyzeSetupDeferredOpenTimer = window.setTimeout(() => {
          analyzeSetupDeferredOpenTimer = null;
          const hD = !!fileInput?.files?.length;
          if (analyzeSetupRequiredLocked || hD) applyAnalyzeSetupDeferredOpen(true);
        }, PRIMARY_COMPACT_ANIM_MS);
      });
    };
    if (!reduceMotion && wasDrawingWait) {
      shell?.classList.add("analyze-setup-shell--drawing-hero-out");
      analyzeSetupHeroOutTimer = window.setTimeout(() => {
        analyzeSetupHeroOutTimer = null;
        runRevealAfterHeroOut();
      }, DRAWING_HERO_OUT_MS);
      return;
    }
    runRevealAfterHeroOut();
  }
  function openAnalyzeSetupModal(options) {
    setWorkspaceMainAnalysisVisible(false);
    analyzeSetupRequiredLocked = options?.lockRequired ?? requiredFilesLocked;
    loadProjectClarifications();
    syncAnalyzeSetupStatus();
    if (setupDrawingBtn) {
      setupDrawingBtn.disabled = analyzeSetupRequiredLocked;
      setupDrawingBtn.classList.toggle("is-disabled", analyzeSetupRequiredLocked);
    }
    if (setupCadBtn) {
      setupCadBtn.disabled = analyzeSetupRequiredLocked;
      setupCadBtn.classList.toggle("is-disabled", analyzeSetupRequiredLocked);
    }
    analyzeLockedHint?.classList.toggle("hidden", !analyzeSetupRequiredLocked);
    updateRequiredCounter();
    syncSetupPreviewFromWorkspace();
    syncAnalyzeSetupDeferredReveal();
  }
  function closeAnalyzeSetupModal() {
    setWorkspaceMainAnalysisVisible(true);
  }
  function tryExecuteAnalysisFromSetup() {
    closeAnalyzeSetupModal();
    syncAnalyzeButton(false);
    if (btnAnalyze.disabled) {
      statusEl.textContent = "Для запуска добавьте изображение чертежа и/или CAD (DWG).";
      statusEl.style.color = "var(--accent)";
      return;
    }
    btnAnalyze.click();
  }
  function closeClarifyModal() {
    if (clarifyModal) {
      clarifyModal.classList.add("hidden");
      clarifyModal.setAttribute("aria-hidden", "true");
      delete clarifyModal.dataset.sessionId;
    }
    if (clarifyModalFields) clarifyModalFields.innerHTML = "";
  }
  let clarifyPreviewScale = 1;
  function applyClarifyZoom() {
    const img = $("clarifyPreviewImg");
    const body = $("clarifyPreviewBody");
    if (!img) return;
    img.draggable = false;
    img.style.transform = `scale(${clarifyPreviewScale})`;
    if (body) {
      const canScroll = (body.scrollWidth > body.clientWidth + 2) || (body.scrollHeight > body.clientHeight + 2) || clarifyPreviewScale > 1.001;
      body.classList.toggle("preview-pan-enabled", Boolean(canScroll));
      body.style.cursor = canScroll ? "grab" : "default";
    }
  }
  function bindClarifyPointerPan(wrap) {
    if (!wrap) return;
    let active = false;
    let pointerId = 0;
    let sx = 0;
    let sy = 0;
    let sl = 0;
    let st = 0;

    wrap.addEventListener("dragstart", (e) => {
      e.preventDefault();
      return false;
    }, { capture: true });

    wrap.addEventListener("pointerdown", (e) => {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      if (e.target.closest("button, a, input, select")) return;
      const im = wrap.querySelector("img");
      if (!im || im.classList.contains("hidden") || !(im.src || "").length) return;

      e.preventDefault();

      const canScroll = (wrap.scrollWidth > wrap.clientWidth + 2) || (wrap.scrollHeight > wrap.clientHeight + 2) || clarifyPreviewScale > 1.001;
      if (!canScroll) return;

      active = true;
      pointerId = e.pointerId;
      sx = e.clientX;
      sy = e.clientY;
      sl = wrap.scrollLeft;
      st = wrap.scrollTop;
      wrap.setPointerCapture(e.pointerId);
      wrap.classList.add("is-preview-panning");
    });
    wrap.addEventListener("pointermove", (e) => {
      if (!active || e.pointerId !== pointerId) return;
      e.preventDefault();
      wrap.scrollLeft = sl - (e.clientX - sx);
      wrap.scrollTop = st - (e.clientY - sy);
    });
    const end = (e) => {
      if (!active || (e && e.pointerId !== undefined && e.pointerId !== pointerId)) return;
      active = false;
      wrap.classList.remove("is-preview-panning");
      try {
        wrap.releasePointerCapture(pointerId);
      } catch (_) {}
      applyClarifyZoom();
    };
    wrap.addEventListener("pointerup", end);
    wrap.addEventListener("pointercancel", end);
    wrap.addEventListener("lostpointercapture", end);
    wrap.addEventListener("pointerenter", () => applyClarifyZoom());
  }
  function setupClarifyPreviewHandlers() {
    const zoomIn = $("clarifyZoomIn");
    const zoomOut = $("clarifyZoomOut");
    const zoomReset = $("clarifyZoomReset");
    const body = $("clarifyPreviewBody");
    if (body?.dataset.handlersAttached) return;
    if (body) body.dataset.handlersAttached = "true";
    zoomIn?.addEventListener("click", () => {
      clarifyPreviewScale = Math.min(4, clarifyPreviewScale * 1.25);
      applyClarifyZoom();
    });
    zoomOut?.addEventListener("click", () => {
      clarifyPreviewScale = Math.max(0.3, clarifyPreviewScale / 1.25);
      applyClarifyZoom();
    });
    zoomReset?.addEventListener("click", () => {
      clarifyPreviewScale = 1;
      applyClarifyZoom();
      if (body) { body.scrollLeft = 0; body.scrollTop = 0; }
    });
    body?.addEventListener("wheel", (e) => {
      e.preventDefault();
      clarifyPreviewScale = Math.min(4, Math.max(0.3, clarifyPreviewScale * (e.deltaY < 0 ? 1.15 : 0.85)));
      applyClarifyZoom();
    }, { passive: false });
    bindClarifyPointerPan(body);
  }
  function openClarifyModal(data) {
    const qs = data.clarification_questions || [];
    if (!clarifyModal || !clarifyModalFields || !data.session_id) return;
    const rawSuggested = data.suggested_tech_process || (currentTechProcess === "auto" ? "laser" : currentTechProcess);
    let initialSelected = rawSuggested;
    if (initialSelected !== "laser" && initialSelected !== "assembly_welding" && initialSelected !== "metal") {
      initialSelected = "laser";
    }
    const techNames = {
      laser: "3. Лазерная / плазменная резка",
      metal: "1. Механическая обработка (токарная, фрезерная и др.)",
      assembly_welding: "2. Сборочный чертеж + сварка/сборка",
    };
    const techDescriptions = {
      laser: data.suggested_tech_process_reason || "По чертежу обнаружена деталь из листового металла (раскрой контура). Рекомендуется лазерный / плазменный раскрой.",
      metal: data.suggested_tech_process_reason || "По чертежу обнаружена деталь со снятием стружки (точение / фрезерование / растачивание).",
      assembly_welding: data.suggested_tech_process_reason || "Обнаружен сборочный чертеж / сварная конструкция.",
    };
    clarifyModal.dataset.selectedTechProcess = initialSelected;
    let defaultBatchSize = 1;
    if (data.batch_size_default && Number(data.batch_size_default) > 0) {
      defaultBatchSize = Number(data.batch_size_default);
    } else if (plannedCalcState?.totals && plannedCalcState.totals["batch_size"]) {
      defaultBatchSize = Number(plannedCalcState.totals["batch_size"]) || 1;
    }
    let defaultSeriesSize = 100;
    if (data.series_size_default && Number(data.series_size_default) > 0) {
      defaultSeriesSize = Number(data.series_size_default);
    } else if (plannedCalcState?.totals && plannedCalcState.totals["series_size"]) {
      defaultSeriesSize = Number(plannedCalcState.totals["series_size"]) || 100;
    }
    let html = `
      <!-- Зеленый блок рекомендации техпроцесса -->
      <div class="clarify-tech-box" id="clarifyTechBox">
        <div class="clarify-tech-header">
          <span class="clarify-tech-badge">⚙️ Рекомендованный техпроцесс</span>
          <span class="clarify-tech-status-tag" id="clarifyTechStatusTag">Предложено системой</span>
        </div>
        <div class="clarify-tech-title" id="clarifyTechTitle">
          ${escHtml(techNames[initialSelected] || techNames.laser)}
        </div>
        <div class="clarify-tech-desc" id="clarifyTechDesc">
          ${escHtml(techDescriptions[initialSelected] || techDescriptions.laser)}
        </div>
        <div class="clarify-tech-actions">
          <button type="button" class="btn clarify-tech-btn-confirm" id="clarifyTechConfirmBtn">
            ✓ Подтвердить
          </button>
          <button type="button" class="btn clarify-tech-btn-change" id="clarifyTechChangeBtn">
            Поменять режим
          </button>
        </div>
        <div class="clarify-tech-options hidden" id="clarifyTechOptionsList">
          <div style="font-size: 12px; font-weight: 700; color: rgba(255,255,255,0.85); margin-bottom: 4px;">Выберите один из 3 режимов:</div>
          <label class="clarify-tech-option-item ${initialSelected === 'metal' ? 'selected' : ''}" data-tech="metal">
            <input type="radio" name="clarifyTechRadio" value="metal" ${initialSelected === 'metal' ? 'checked' : ''} />
            <span>1. Деталь (механическая обработка: токарная, фрезерная и др.)</span>
          </label>
          <label class="clarify-tech-option-item ${initialSelected === 'assembly_welding' ? 'selected' : ''}" data-tech="assembly_welding">
            <input type="radio" name="clarifyTechRadio" value="assembly_welding" ${initialSelected === 'assembly_welding' ? 'checked' : ''} />
            <span>2. Сборочный чертеж + сварка/сборка</span>
          </label>
          <label class="clarify-tech-option-item ${initialSelected === 'laser' ? 'selected' : ''}" data-tech="laser">
            <input type="radio" name="clarifyTechRadio" value="laser" ${initialSelected === 'laser' ? 'checked' : ''} />
            <span>3. Лазерная / плазменная резка</span>
          </label>
        </div>
      </div>
      <!-- Блок параметров партии и серийности для калькуляции -->
      <div class="clarify-batch-box">
        <div style="font-size: 13px; font-weight: 700; color: #fff; margin-bottom: 10px;">
          Параметры партии и серийности для калькуляции:
        </div>
        <div class="clarify-batch-grid">
          <div>
            <label class="clarify-batch-label" for="clarifyBatchSizeInput" style="font-size: 12px; margin-bottom: 4px; display: block;">
              Кол-во в партии (текущий заказ):
            </label>
            <div class="clarify-batch-input-row">
              <input type="number" id="clarifyBatchSizeInput" class="clarify-batch-input" min="1" step="1" value="${defaultBatchSize}" />
              <span class="clarify-batch-unit">шт.</span>
            </div>
            <div class="clarify-batch-hint" style="font-size: 11px; margin-top: 4px; line-height: 1.35;">
              Фактический объём текущего запуска. На него относится разовая наладка (Тпз) и запуск.
            </div>
          </div>
          <div>
            <label class="clarify-batch-label" for="clarifySeriesSizeInput" style="font-size: 12px; margin-bottom: 4px; display: block;">
              Кол-во в серии (базовый тираж):
            </label>
            <div class="clarify-batch-input-row">
              <input type="number" id="clarifySeriesSizeInput" class="clarify-batch-input" min="1" step="1" value="${defaultSeriesSize}" />
              <span class="clarify-batch-unit">шт.</span>
            </div>
            <div class="clarify-batch-hint" style="font-size: 11px; margin-top: 4px; line-height: 1.35;">
              Плановый серийный масштаб. Определяет минимальную цену детали при регулярной серии.
            </div>
          </div>
        </div>
      </div>
    `;
    if (qs.length > 0) {
      html += `
        <div style="font-size: 13px; font-weight: 700; color: var(--accent); margin: 12px 0 6px 0;">
          Дополнительные уточняющие вопросы по чертежу:
        </div>
      `;
      html += qs
        .map(
          (q, i) =>
            `<div class="clarify-field"><label for="clarifyAns${i}">${escHtml(q)}</label><textarea id="clarifyAns${i}" data-index="${i}" placeholder="Ваш ответ"></textarea></div>`
        )
        .join("");
    }
    clarifyModalFields.innerHTML = html;
    clarifyModal.dataset.sessionId = data.session_id;
    const techBox = $("clarifyTechBox");
    const confirmBtn = $("clarifyTechConfirmBtn");
    const changeBtn = $("clarifyTechChangeBtn");
    const optionsList = $("clarifyTechOptionsList");
    const techTitle = $("clarifyTechTitle");
    const techDesc = $("clarifyTechDesc");
    const statusTag = $("clarifyTechStatusTag");
    confirmBtn?.addEventListener("click", () => {
      techBox?.classList.add("is-confirmed");
      if (confirmBtn) {
        confirmBtn.textContent = "✓ Подтверждено";
        confirmBtn.style.opacity = "0.9";
      }
      if (statusTag) {
        statusTag.textContent = "Режим подтвержден пользователем";
        statusTag.style.background = "rgba(16, 185, 129, 0.4)";
      }
      optionsList?.classList.add("hidden");
    });
    changeBtn?.addEventListener("click", () => {
      optionsList?.classList.toggle("hidden");
    });
    const radioItems = optionsList?.querySelectorAll(".clarify-tech-option-item");
    radioItems?.forEach((item) => {
      item.addEventListener("click", () => {
        const selectedVal = item.getAttribute("data-tech");
        if (!selectedVal) return;
        clarifyModal.dataset.selectedTechProcess = selectedVal;
        radioItems.forEach((r) => {
          r.classList.remove("selected");
          const radio = r.querySelector("input[type=radio]");
          if (radio) radio.checked = false;
        });
        item.classList.add("selected");
        const curRadio = item.querySelector("input[type=radio]");
        if (curRadio) curRadio.checked = true;
        if (techTitle) techTitle.textContent = techNames[selectedVal] || selectedVal;
        if (techDesc) techDesc.textContent = techDescriptions[selectedVal] || "";
        if (statusTag) {
          statusTag.textContent = "Выбран пользователем";
          statusTag.style.background = "rgba(59, 130, 246, 0.25)";
          statusTag.style.color = "#60a5fa";
        }
        if (confirmBtn) {
          confirmBtn.textContent = "✓ Подтвердить";
          confirmBtn.style.opacity = "1";
        }
      });
    });
    const clarifyImg = $("clarifyPreviewImg");
    const clarifyPlaceholder = $("clarifyPreviewPlaceholder");
    let previewSrc = "";
    if (data.preview_png_base64) {
      previewSrc = "data:image/png;base64," + data.preview_png_base64;
    } else if (previewImg && previewImg.src && !previewImg.src.endsWith("#")) {
      previewSrc = previewImg.src;
    } else if (setupPreviewImg && setupPreviewImg.src && !setupPreviewImg.src.endsWith("#")) {
      previewSrc = setupPreviewImg.src;
    } else if (fileInput && fileInput.files && fileInput.files[0]) {
      const f = fileInput.files[0];
      const ext = fileExt(f.name);
      if (["png", "jpg", "jpeg", "webp", "bmp"].includes(ext)) {
        previewSrc = URL.createObjectURL(f);
      }
    }
    if (clarifyImg) {
      if (previewSrc) {
        clarifyImg.src = previewSrc;
        clarifyImg.draggable = false;
        clarifyImg.classList.remove("hidden");
        clarifyImg.style.display = "block";
        if (clarifyPlaceholder) {
          clarifyPlaceholder.classList.add("hidden");
          clarifyPlaceholder.style.display = "none";
        }
      } else {
        clarifyImg.classList.add("hidden");
        clarifyImg.style.display = "none";
        if (clarifyPlaceholder) {
          clarifyPlaceholder.textContent = "Чертёж недоступен для предпросмотра";
          clarifyPlaceholder.classList.remove("hidden");
          clarifyPlaceholder.style.display = "block";
        }
      }
    }
    try {
      clarifyPreviewScale = 1;
      applyClarifyZoom();
      setupClarifyPreviewHandlers();
    } catch (err) {
      console.warn("clarify preview setup error:", err);
    }
    const modalTitleEl = $("clarifyModalTitle");
    const modalIntroEl = $("clarifyModalIntro");
    if (modalTitleEl) {
      modalTitleEl.textContent = qs.length > 0
        ? "Уточнения и параметры перед итоговым отчётом"
        : "Подтверждение параметров изготовления";
    }
    if (modalIntroEl) {
      modalIntroEl.textContent = qs.length > 0
        ? "Ответьте на уточняющие вопросы по чертежу и подтвердите параметры заказа для точного расчёта."
        : "ИИ определил рекомендованный техпроцесс по чертежу. Проверьте режим, укажите размер партии и подтвердите запуск расчёта.";
    }
    clarifyModal.classList.remove("hidden");
    clarifyModal.setAttribute("aria-hidden", "false");
    clarifyModal.scrollTop = 0;
    try {
      const firstTa = clarifyModalFields.querySelector("textarea");
      if (firstTa) {
        firstTa.focus();
      } else {
        const confirmBtn = $("clarifyTechConfirmBtn");
        if (confirmBtn) {
          confirmBtn.focus();
        } else {
          const batchInput = $("clarifyBatchSizeInput");
          batchInput?.focus();
        }
      }
    } catch (err) {
      console.warn("clarify modal focus error:", err);
    }
  }
  function applyAnalyzeResult(data) {
    lastData = data;
    lastBaseResultPlain = extractMainReportPlain(data);
    setActiveRecord(data.record ?? null);
    renderQuota(data.quota);
    const cadAi = String(data.cad_ai_report ?? "").trim();
    if (cadAi) cadReportText = cadAi;
    renderResultWithSupplements(data.validation || [], data.body_lines || [], lastBaseResultPlain);
    outTech.textContent = data.tech || "";
    outOtk.textContent = data.otk || "";
    outGlossary.textContent = data.glossary || "";
    const ecoBase =
      (data.economics && String(data.economics).trim()) ||
      "Блок ЭКОНОМИЧЕСКИЙ РАСЧЕТ не найден в ответе ИИ. Проверьте полный отчет во вкладке РЕЗУЛЬТАТ или повторите анализ.";
    outEconomics.textContent = ecoBase + formatEconomicsSnapshotNote(data.economics_snapshot);
    const pureBanner = $("pureCostBanner");
    const pureValEl = $("pureCostVal");
    let pureVal = data.economics_snapshot?.pure_cost || null;
    if (!pureVal) {
      const allText = (data.economics || "") + "\n" + (lastBaseResultPlain || "");
      const match =
        allText.match(/Чистая\s+себестоимость(?:\s+детали)?\s+по\s+чертежу[^:\n]*:\s*([0-9\s.,]+)\s*руб/i) ||
        allText.match(/Чистая\s+технологическая\s+себестоимость[^:\n]*:\s*([0-9\s.,]+)\s*руб/i) ||
        allText.match(/ИТОГО\s+ЧИСТАЯ\s+ТЕХНОЛОГИЧЕСКАЯ\s+СЕБЕСТОИМОСТЬ[^:\n]*:\s*([0-9\s.,]+)\s*руб/i);
      if (match) {
        pureVal = match[1].trim();
      }
    }
    if (pureBanner && pureValEl) {
      if (pureVal) {
        pureValEl.textContent = pureVal.endsWith("руб.") ? pureVal : pureVal + " руб.";
        pureBanner.classList.remove("hidden");
      } else {
        pureBanner.classList.add("hidden");
      }
    }
    renderClarifications(data.clarification_questions || []);
    if (data.preview_png_base64) {
      showDrawingPreviewFromSrc("data:image/png;base64," + data.preview_png_base64);
    }
    const apiLine = data.api_usage?.summary_ru;
    if (apiLine) log("Расход API: " + apiLine);
    if (data.tech_card_attached) log("Технологическая карта: использовано символов текста " + (data.tech_card_chars ?? "?"));
    const nQ = (data.clarification_questions || []).length;
    if (nQ) log(`В отчёте: уточнений — ${nQ}, см. блок над вкладками.`);
    if (data.cached) {
      log("Повторный анализ: данные чертежа и параметры идентичны сохраненной версии, отчет загружен из базы данных без изменений.");
      statusEl.textContent = "✅ Анализ завершен (повторный анализ — данные не изменились)";
    } else if (nQ) {
      statusEl.textContent = "Анализ завершён — проверьте доп. вопросы в тексте отчёта.";
    } else {
      statusEl.textContent = apiLine ? "✅ Анализ завершен — см. ЛОГИ (расход API)" : "✅ Анализ завершен";
    }
    statusEl.style.color = "var(--success)";
    setWorkspaceMainAnalysisVisible(true);
    activateTab("result");
  }
  function syncAnalyzeButton(busy) {
    if (busy) {
      btnAnalyze.disabled = true;
      return;
    }
    const quotaOk = !currentQuota || currentQuota.remaining_today > 0;
    btnAnalyze.disabled = !quotaOk || !canRunWorkspaceAnalysis();
    updateRequiredCounter();
    syncAnalyzeSetupDeferredReveal();
  }
  function showApp(show) {
    appLayout.classList.toggle("hidden", !show);
  }
  function setWorkspaceMainAnalysisVisible(show) {
    workspaceAnalysisShell?.classList.toggle("hidden", !show);
    workspaceMainIdle?.classList.toggle("hidden", show);
  }
  function openUserProfileModal() {
    if (!userProfileModal) return;
    userProfileModal.classList.remove("hidden");
    userProfileModal.setAttribute("aria-hidden", "false");
  }
  function closeUserProfileModal() {
    if (!userProfileModal) return;
    userProfileModal.classList.add("hidden");
    userProfileModal.setAttribute("aria-hidden", "true");
  }
  function showAuth(show) {
    authScreen.classList.toggle("hidden", !show);
  }
  function clearAuthHeadingMotionStyles() {
    const title = $("authPanelTitle");
    const sub = $("authPanelSubtitle");
    [title, sub].forEach((el) => {
      if (!el) return;
      el.style.opacity = "";
      el.style.transform = "";
      el.style.transition = "";
    });
  }
  function resetAuthPanelToLogin() {
    if (loginError) loginError.textContent = "";
    clearAuthHeadingMotionStyles();
    const title = $("authPanelTitle");
    const sub = $("authPanelSubtitle");
    if (title) title.textContent = "Вход специалиста";
    if (sub) sub.textContent = "Введите логин и пароль, чтобы получить доступ к демо-сервису.";
    if (authLoginView) {
      authLoginView.classList.add("auth-form-pane--active");
    }
  }
  function updatePostAuthTime() {
    const t = new Date().toLocaleTimeString("ru-RU");
    if (workspaceTime) workspaceTime.textContent = t;
  }
  function requireAuthScreen() {
    showAuth(true);
    resetAuthPanelToLogin();
    closeUserProfileModal();
    setWorkspaceMainAnalysisVisible(false);
    showApp(false);
    drawer.classList.add("hidden");
    currentQuota = null;
    currentUserId = null;
    lastSessionPayload = null;
    btnAnalyze.disabled = true;
    const ua = $("btnUsersAdmin");
    if (ua) ua.classList.add("hidden");
  }
  function performLogout() {
    suppressDemoWorkspaceDefaults = false;
    workspaceProfileAppliedForSession = false;
    try {
      sessionStorage.removeItem(ECON_LAST_SAVED_SLOT_KEY);
    } catch (_) {}
    setToken("");
    history.replaceState({ spa: 1 }, "", ROUTES.auth);
    requireAuthScreen();
    document.title = "Вход — МГНОВЕННАЯ СМЕТА demo";
  }
  function renderQuota(quota) {
    currentQuota = quota;
    const warnLimited = quota.daily_limit >= 0 && quota.remaining_today <= 1;
    if (quota.daily_limit < 0) {
      quotaDetails.textContent = `Безлимитный доступ, использовано сегодня: ${quota.used_today}`;
    } else {
      quotaDetails.textContent = `Осталось: ${quota.remaining_today} из ${quota.daily_limit}`;
    }
    quotaDetails.classList.toggle("quota-warn", warnLimited);
    if (workspaceQuotaDisplay) {
      if (quota.daily_limit < 0) {
        workspaceQuotaDisplay.textContent = `Сегодня: ${quota.used_today} анализов · безлимит`;
      } else {
        workspaceQuotaDisplay.textContent = `Лимит сегодня: ${quota.remaining_today} / ${quota.daily_limit}`;
      }
      workspaceQuotaDisplay.classList.toggle("workspace-quota-warn", warnLimited);
    }
    syncAnalyzeButton(false);
  }
  function renderDashboard(payload) {
    const dash = payload?.dashboard;
    const user = payload?.user;
    if (!dash || !user) return;
    const name = user.display_name || user.login || "—";
    const org = user.company || "—";
    const role = user.is_admin ? "Администратор" : "Инженер-технолог";
    const line = $("cabinetUserLine");
    if (line) line.textContent = `${name} · ${org}`;
    const dn = $("cabinetDisplayName");
    if (dn) dn.textContent = name;
    const co = $("cabinetOrg");
    if (co) co.textContent = org;
    const cr = $("cabinetRole");
    if (cr) cr.textContent = role;
    const da = $("dashAnalyses");
    if (da) da.textContent = String(dash.analyses_total ?? 0);
    const dd = $("dashDocs");
    if (dd) dd.textContent = String(dash.documents_total ?? 0);
    const ds = $("dashSaving");
    if (ds) ds.textContent = `${dash.savings_percent ?? "—"}%`;
    const de = $("dashErrors");
    if (de) de.textContent = String(dash.unfinished_analyses ?? 0);
  }
  function renderSession(data) {
    lastSessionPayload = data;
    userInfo.textContent = data.user.display_name || data.user.login;
    if (workspaceUserName) workspaceUserName.textContent = data.user.display_name || data.user.login;
    currentUserId = data.user.user_id ?? null;
    const ua = $("btnUsersAdmin");
    if (ua) ua.classList.toggle("hidden", !data.user.is_admin);
    renderQuota(data.quota);
    renderDashboard(data);
    showAuth(false);
    showApp(true);
    closeUserProfileModal();
    if (workspaceAnalysisShell?.classList.contains("hidden")) {
      openAnalyzeSetupModal({ lockRequired: requiredFilesLocked });
    }
    if (workspaceConnection) workspaceConnection.textContent = "подключено";
    updatePostAuthTime();
    void (async () => {
      await applyWorkspaceProfileForUser(data.user);
      try {
        lastErpClientSnapshot = await api("/api/integrations/erp", { headers: authHeaders() });
      } catch (_) {
        lastErpClientSnapshot = null;
      }
    })();
    openTrainingChoiceModal();
  }
  function fileExt(name) {
    const i = name.lastIndexOf(".");
    return i === -1 ? "" : name.slice(i + 1).toLowerCase();
  }
  function log(msg) {
    outLogs.textContent += `> ${msg}\n`;
    outLogs.scrollTop = outLogs.scrollHeight;
  }
  function syncAnalysisPanelAppearance(mode) {
    analysisPanelVisualMode = mode;
    const progressRegion = $("workspaceProgressRegion") || analysisProgressEl?.closest(".workspace-progress-region");
    if (progressRegion) {
      progressRegion.classList.toggle("is-completed", mode === "completed");
    }
    if (!analysisProgressEl) return;
    analysisProgressEl.classList.remove("analysis-progress--idle", "analysis-progress--running", "analysis-progress--completed", "analysis-progress--error");
    analysisProgressEl.classList.add(`analysis-progress--${mode}`);
    if (mode === "idle") {
      workspaceAnalysisStepDefs = [];
      workspaceStepsCompleted = 0;
    } else if (mode === "completed") {
      workspaceStepsCompleted = workspaceAnalysisStepDefs.length;
    }
    renderWorkspaceAnalysisProgress();
  }
  function initWorkspaceAnalysisSteps(hasCad, hasMain) {
    const steps = [{ title: "Подготовка данных", sub: "Проверка файлов и параметров" }];
    if (hasCad) steps.push({ title: "CAD-анализ", sub: "Обработка CAD-модели" });
    if (hasMain) steps.push({ title: "Анализ ИИ", sub: "По изображению чертежа (ТК не требуется)" });
    steps.push({ title: "Сборка результата", sub: "Вкладки и превью" });
    workspaceAnalysisStepDefs = steps;
    workspaceStepsCompleted = 0;
    renderWorkspaceAnalysisProgress();
  }
  function initCompleteAnalysisSteps() {
    workspaceAnalysisStepDefs = [
      { title: "Формирование отчёта", sub: "ИИ по вашим ответам" },
      { title: "Сборка результата", sub: "Обновление вкладок" },
    ];
    workspaceStepsCompleted = 0;
    renderWorkspaceAnalysisProgress();
  }
  function bumpWorkspaceProgress() {
    const n = workspaceAnalysisStepDefs.length;
    if (n === 0) return;
    workspaceStepsCompleted = Math.min(n, workspaceStepsCompleted + 1);
    renderWorkspaceAnalysisProgress();
  }
  function renderWorkspaceAnalysisProgress() {
    const defs = workspaceAnalysisStepDefs;
    const n = defs.length;
    const doneCount = workspaceStepsCompleted;
    if (flowFill) {
      const pct = n ? Math.min(100, Math.round((doneCount / n) * 100)) : 0;
      flowFill.style.width = `${pct}%`;
    }
    if (flowPercent) flowPercent.textContent = `${n ? Math.min(100, Math.round((doneCount / n) * 100)) : 0}%`;
    if (!flowStepsEl) return;
    if (n === 0) {
      if (analysisPanelVisualMode === "idle") {
        flowStepsEl.innerHTML =
          '<div class="flow-pill flow-pill--placeholder"><strong>Прогресс не запущен</strong><br />Добавьте файлы и запустите анализ</div>';
      } else {
        flowStepsEl.innerHTML = "";
      }
      return;
    }
    flowStepsEl.innerHTML = defs
      .map((s, i) => {
        const done = i < doneCount;
        const current =
          analysisPanelVisualMode === "running" && !done && i === doneCount && doneCount < n;
        const pillCls = ["flow-pill", done ? "done" : "", current ? "current" : ""].filter(Boolean).join(" ");
        const statusLine = done ? "Готово" : current ? "Выполняется…" : "Ожидает";
        return `<div class="${pillCls}"><strong>${i + 1}. ${escHtml(s.title)}</strong><br />${escHtml(statusLine)}</div>`;
      })
      .join("");
  }
  function setBusy(busy, outcomeWhenIdle = "idle") {
    if (busy) {
      syncAnalyzeButton(true);
      btnAnalyze.textContent = "⏳ Выполняется анализ...";
      syncAnalysisPanelAppearance("running");
      return;
    }
    if (outcomeWhenIdle === "waiting_clarification") {
      btnAnalyze.disabled = true;
      btnAnalyze.textContent = "⏳ Ожидание подтверждения...";
      if (analysisProgressEl) {
        analysisProgressEl.classList.remove("analysis-progress--idle");
        analysisProgressEl.classList.add("analysis-progress--running");
      }
      return;
    }
    syncAnalyzeButton(false);
    btnAnalyze.textContent = "🚀 ЗАПУСТИТЬ АНАЛИЗ";
    if (outcomeWhenIdle === "success") {
      syncAnalysisPanelAppearance("completed");
    } else if (outcomeWhenIdle === "error") {
      syncAnalysisPanelAppearance("error");
    } else {
      syncAnalysisPanelAppearance("idle");
    }
  }
  let analysisLoadingTimer = null;
  function showAnalysisLoadingScreen(show, title, subtitle, statusText) {
    const overlay = $("analysisLoadingOverlay");
    if (!overlay) return;
    const titleEl = $("analysisLoadingTitle");
    const subEl = $("analysisLoadingSubtitle");
    const statusEl = $("analysisLoadingStatus");
    if (show) {
      if (title && titleEl) titleEl.textContent = title;
      if (subtitle && subEl) subEl.textContent = subtitle;
      if (statusText && statusEl) statusEl.textContent = statusText;
      if (analysisLoadingTimer) {
        clearTimeout(analysisLoadingTimer);
        analysisLoadingTimer = null;
      }
      overlay.classList.remove("hidden");
      overlay.setAttribute("aria-hidden", "false");
      void overlay.offsetWidth;
      overlay.classList.add("is-visible");
    } else {
      overlay.classList.remove("is-visible");
      overlay.setAttribute("aria-hidden", "true");
      if (analysisLoadingTimer) clearTimeout(analysisLoadingTimer);
      analysisLoadingTimer = setTimeout(() => {
        if (!overlay.classList.contains("is-visible")) {
          overlay.classList.add("hidden");
        }
        analysisLoadingTimer = null;
      }, 420);
    }
  }
  function renderResult(validation, bodyLines) {
    const text = [...(validation || []).map((v) => v.text || ""), ...(bodyLines || []).map((r) => r.text || "")].join("\n");
    renderFormattedResult(text);
  }
  function looksLikeHeading(line) {
    const v = (line || "").trim();
    if (!v) return false;
    if (v.length < 3 || v.length > 96) return false;
    if (/^[A-ZА-Я0-9\s\-()\/]+:$/.test(v)) return true;
    if (/^[A-ZА-Я][A-ZА-Я0-9\s\-()\/]{4,}$/.test(v) && !/[a-zа-я]/.test(v)) return true;
    return false;
  }
  function renderFormattedResultInto(targetEl, text, defaultTitle = "Результат анализа") {
    if (!targetEl) return;
    const fullText = String(text || "").trim();
    const lines = fullText.split("\n");
    const sections = [];
    let current = { title: defaultTitle, body: [] };
    for (const raw of lines) {
      const line = String(raw || "").trimEnd();
      if (looksLikeHeading(line)) {
        if ((current.body.join("\n").trim() || "").length || current.title) sections.push(current);
        current = { title: line.replace(/:$/, ""), body: [] };
      } else {
        current.body.push(line);
      }
    }
    if ((current.body.join("\n").trim() || "").length || current.title) sections.push(current);
    targetEl.innerHTML = "";
    const filtered = sections.filter((s) => (s.body.join("\n").trim() || "").length > 0);
    if (filtered.length === 0 && fullText) {
      const wrap = document.createElement("div");
      wrap.className = "result-section result-section--raw";
      const body = document.createElement("pre");
      body.className = "result-section-body";
      body.style.whiteSpace = "pre-wrap";
      body.style.margin = "0";
      body.textContent = fullText;
      wrap.appendChild(body);
      targetEl.appendChild(wrap);
      return;
    }
    filtered.forEach((s) => {
      const card = document.createElement("section");
      card.className = "result-section";
      const title = document.createElement("h3");
      title.className = "result-section-title";
      title.textContent = s.title || "Раздел";
      const body = document.createElement("div");
      body.className = "result-section-body";
      body.textContent = s.body.join("\n").trim();
      card.appendChild(title);
      card.appendChild(body);
      targetEl.appendChild(card);
    });
  }
  function renderFormattedResult(text) {
    renderFormattedResultInto(outResult, text, "Результат анализа");
  }
  function applyPreviewZoomToImg(img) {
    if (!img) return;
    if (img.classList.contains("hidden") || !img.naturalWidth || !img.naturalHeight) {
      img.style.transform = "";
      img.style.width = "";
      img.style.height = "";
      img.style.maxWidth = "";
      return;
    }
    if (previewScale === 1) {
      img.style.transform = "";
      img.style.width = "";
      img.style.height = "";
      img.style.maxWidth = "";
      return;
    }
    const w = Math.round(img.naturalWidth * previewScale);
    const h = Math.round(img.naturalHeight * previewScale);
    img.style.transform = "";
    img.style.maxWidth = "none";
    img.style.width = `${w}px`;
    img.style.height = `${h}px`;
  }
  function syncPreviewPanCursor() {
    [previewWrap, setupPreviewWrap].forEach((w) => {
      if (!w) return;
      const im = w.querySelector("img");
      const hasImg = im && !im.classList.contains("hidden") && (im.src || "").length > 5;
      const canScroll = (w.scrollWidth > w.clientWidth + 2) || (w.scrollHeight > w.clientHeight + 2) || previewScale > 1.001;
      w.classList.toggle("preview-pan-enabled", Boolean(hasImg && canScroll));
    });
  }
  function setPreviewScale(s) {
    previewScale = Math.min(4, Math.max(0.25, s));
    applyPreviewZoomToImg(previewImg);
    applyPreviewZoomToImg(setupPreviewImg);
    syncPreviewPanCursor();
  }
  function bindPreviewPointerPan(wrap) {
    if (!wrap) return;
    let active = false;
    let pointerId = 0;
    let sx = 0;
    let sy = 0;
    let sl = 0;
    let st = 0;

    // Блокируем нативный drag-and-drop картинки браузера (чтобы не перетаскивался файл)
    wrap.addEventListener("dragstart", (e) => {
      e.preventDefault();
      return false;
    }, { capture: true });

    wrap.addEventListener("pointerdown", (e) => {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      if (e.target.closest("button, a, input, select, .ds-drawing-zoom")) return;
      const im = wrap.querySelector("img");
      if (!im || im.classList.contains("hidden") || !(im.src || "").length) return;

      // Предотвращаем дефолтное выделение и браузерное перетаскивание файла
      e.preventDefault();

      const canScroll = (wrap.scrollWidth > wrap.clientWidth + 2) || (wrap.scrollHeight > wrap.clientHeight + 2) || previewScale > 1.001;
      if (!canScroll) return;

      active = true;
      pointerId = e.pointerId;
      sx = e.clientX;
      sy = e.clientY;
      sl = wrap.scrollLeft;
      st = wrap.scrollTop;
      wrap.setPointerCapture(e.pointerId);
      wrap.classList.add("is-preview-panning");
    });
    wrap.addEventListener("pointermove", (e) => {
      if (!active || e.pointerId !== pointerId) return;
      e.preventDefault();
      wrap.scrollLeft = sl - (e.clientX - sx);
      wrap.scrollTop = st - (e.clientY - sy);
    });
    const end = (e) => {
      if (!active || (e && e.pointerId !== undefined && e.pointerId !== pointerId)) return;
      active = false;
      wrap.classList.remove("is-preview-panning");
      try {
        wrap.releasePointerCapture(pointerId);
      } catch (_) {
      }
      syncPreviewPanCursor();
    };
    wrap.addEventListener("pointerup", end);
    wrap.addEventListener("pointercancel", end);
    wrap.addEventListener("lostpointercapture", end);
    wrap.addEventListener("pointerenter", () => syncPreviewPanCursor());
  }
  function showDrawingPreviewFromSrc(src) {
    if (!src) return;
    setPreviewScale(1);
    if (previewImg) {
      previewImg.src = src;
      previewImg.draggable = false;
      previewImg.classList.remove("hidden");
    }
    if (setupPreviewImg) {
      setupPreviewImg.src = src;
      setupPreviewImg.draggable = false;
      setupPreviewImg.classList.remove("hidden");
    }
    previewPlaceholder?.classList.add("hidden");
    setupPreviewPlaceholder?.classList.add("hidden");
    requestAnimationFrame(() => syncPreviewPanCursor());
    setTimeout(() => syncPreviewPanCursor(), 50);
  }
  function hideDrawingPreviews() {
    if (previewImg) {
      previewImg.classList.add("hidden");
      previewImg.removeAttribute("src");
    }
    if (setupPreviewImg) {
      setupPreviewImg.classList.add("hidden");
      setupPreviewImg.removeAttribute("src");
    }
    if (previewPlaceholder) {
      previewPlaceholder.textContent = PLACEHOLDER_DEFAULT;
      previewPlaceholder.classList.remove("hidden");
    }
    if (setupPreviewPlaceholder) {
      setupPreviewPlaceholder.textContent = SETUP_PREVIEW_DEFAULT;
      setupPreviewPlaceholder.classList.remove("hidden");
    }
    setPreviewScale(1);
  }
  function setPreviewLoadingBoth(message) {
    const m = message || "Формируем превью...";
    if (previewPlaceholder) {
      previewPlaceholder.textContent = m;
      previewPlaceholder.classList.remove("hidden");
    }
    if (setupPreviewPlaceholder) {
      setupPreviewPlaceholder.textContent = m;
      setupPreviewPlaceholder.classList.remove("hidden");
    }
    if (previewImg) {
      previewImg.classList.add("hidden");
      previewImg.removeAttribute("src");
    }
    if (setupPreviewImg) {
      setupPreviewImg.classList.add("hidden");
      setupPreviewImg.removeAttribute("src");
    }
  }
  function syncSetupPreviewFromWorkspace() {
    if (!setupPreviewImg || !setupPreviewPlaceholder) return;
    if (previewImg?.src && !previewImg.classList.contains("hidden")) {
      setupPreviewImg.src = previewImg.src;
      setupPreviewImg.classList.remove("hidden");
      setupPreviewPlaceholder.classList.add("hidden");
    } else {
      setupPreviewImg.removeAttribute("src");
      setupPreviewImg.classList.add("hidden");
      setupPreviewPlaceholder.textContent = SETUP_PREVIEW_DEFAULT;
      setupPreviewPlaceholder.classList.remove("hidden");
    }
    setPreviewScale(previewScale);
  }
  function clearOutputs() {
    outResult.textContent = "";
    if (outCad) outCad.textContent = "";
    cadReportText = "";
    cadContextPayload = "";
    cadBridgeReportReady = false;
    outTech.textContent = "";
    outOtk.textContent = "";
    outGlossary.textContent = "";
    outEconomics.textContent = ""; $("pureCostBanner")?.classList.add("hidden");
    lastData = null;
    lastBaseResultPlain = "";
    activeRecord = null;
    renderClarifications([]);
    hideDrawingPreviews();
    updateRequiredCounter();
    syncAnalysisPanelAppearance("idle");
    syncAnalyzeSetupStatus();
    syncSetupPreviewFromWorkspace();
  }
  function collectEnterpriseSettings() {
    const settings = {};
    for (const [key, el] of Object.entries(enterpriseFields)) {
      const value = (el?.value || "").trim();
      if (value) settings[key] = value;
    }
    return settings;
  }
  function fillEnterpriseSettings(settings) {
    for (const [key, el] of Object.entries(enterpriseFields)) {
      if (settings?.[key] !== undefined && settings[key] !== null) el.value = settings[key];
    }
  }
  async function loadEnterpriseSettings() {
    const data = await api("/api/settings/enterprise", { headers: authHeaders() }).catch(() => null);
    if (data?.settings) fillEnterpriseSettings(data.settings);
  }
  async function saveEnterpriseSettings() {
    const data = await api("/api/settings/enterprise", {
      method: "PUT",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify(collectEnterpriseSettings()),
    });
    fillEnterpriseSettings(data.settings);
    saveActiveTemplateOverride();
    log("Параметры предприятия сохранены");
  }
  async function saveEnterpriseSettingsSilent() {
    const data = await api("/api/settings/enterprise", {
      method: "PUT",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify(collectEnterpriseSettings()),
    });
    if (data?.settings) fillEnterpriseSettings(data.settings);
  }
  function isDemoUser(user) {
    return String(user?.login || "")
      .trim()
      .toLowerCase() === DEMO_USER_LOGIN;
  }
  function isUserTestUser(user) {
    return String(user?.login || "")
      .trim()
      .toLowerCase() === USER_TEST_LOGIN;
  }
  function enterpriseSettingsHasValues(settings) {
    if (!settings || typeof settings !== "object") return false;
    return Object.values(settings).some((v) => String(v ?? "").trim());
  }
  function economicsBundleHasImportData(bundle) {
    if (!bundle || bundle.v !== ECON_STORAGE_VERSION) return false;
    const t = bundle.tables || {};
    const mat = normalizeMaterialsBucket(t.materials);
    const rowCount =
      mat.form4.section1.length +
      mat.form4.section2.length +
      mat.form5.length +
      mat.form6.length;
    if (rowCount > 0) return true;
    const lab = normalizeLaborBucket(t.labor);
    if (lab.salary.length || lab.form7.length) return true;
    if (normalizeServicesBucket(t.services).length) return true;
    if (String(bundle.legacyText || "").trim()) return true;
    return false;
  }
  function buildEmptyEcoBundle() {
    return {
      v: ECON_STORAGE_VERSION,
      mode: "file_manual",
      fileLabel: null,
      mainFields: [],
      hasVat: false,
      cycle: [],
      tables: {
        norms: defaultNormsState(),
        materials: defaultMaterialsState(),
        labor: defaultLaborState(),
        services: [],
      },
      planned_calc: defaultPlannedCalcState(),
    };
  }
  async function persistEconomicsWorkspaceToServer() {
    if (suppressEconomicsServerSync || !accessToken) return;
    const bundle = collectEcoBundleFromDom();
    await api("/api/settings/economics-workspace", {
      method: "PUT",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({ bundle }),
    }).catch(() => {});
  }
  function schedulePersistEconomicsWorkspace() {
    if (suppressEconomicsServerSync || !accessToken) return;
    if (economicsServerSaveTimer) clearTimeout(economicsServerSaveTimer);
    economicsServerSaveTimer = setTimeout(() => {
      economicsServerSaveTimer = null;
      void persistEconomicsWorkspaceToServer();
    }, 450);
  }
  async function loadEconomicsWorkspaceFromServer() {
    const data = await api("/api/settings/economics-workspace", { headers: authHeaders() }).catch(() => null);
    const bundle = normalizeEcoBundle(data?.bundle);
    if (!bundle) return false;
    suppressEconomicsServerSync = true;
    try {
      applyEcoBundleToDom(bundle);
      mirrorEcoEntryToWorkspaceSlots(collectEcoBundleFromDom());
    } finally {
      suppressEconomicsServerSync = false;
    }
    return true;
  }
  async function applyDemoKorpusWorkspaceSample(options = {}) {
    const demo = window.SMART_ENGINEER_DEMO_KORPUS;
    if (!demo || typeof demo !== "object") {
      if (!options.silent) log("Файл demo_korpus_workspace.js не загружен — демо-данные недоступны.");
      return;
    }
    try {
      fillEnterpriseSettings(demo.enterprise || {});
      await saveEnterpriseSettingsSilent().catch(() => {});
    } catch (_) {
    }
    const bundle = {
      v: ECON_STORAGE_VERSION,
      mode: demo.ecoMode || "basic",
      fileLabel: demo.ecoFileLabel || null,
      mainFields: [],
      hasVat: false,
      cycle: [],
      tables: demo.tables,
      planned_calc: { ...defaultPlannedCalcState(), ...(demo.planned_calc || {}) },
    };
    applyEcoBundleToDom(bundle);
    mirrorEcoEntryToWorkspaceSlots(collectEcoBundleFromDom());
    schedulePersistEconomicsWorkspace();
    loadProjectClarifications();
    currentProjectClarifications.length = 0;
    (demo.clarifications || []).forEach((line) => {
      const s = String(line || "").trim();
      if (s) currentProjectClarifications.push(s);
    });
    saveProjectClarifications();
    cadReportText = demo.cadReportText || "";
    cadContextPayload = (demo.cadContextPayload || "").trim() || cadReportText;
    cadBridgeReportReady = !!(cadReportText || "").trim();
    renderCadReportPanel();
    syncAnalyzeSetupStatus();
    syncAnalyzeSetupDeferredReveal();
    syncAnalyzeButton(false);
    updateRequiredCounter();
    if (!options.silent) {
      log(
        "Подставлен пример комплекта по чертежу БПАГ.313319.15.50.401 «Корпус»: предприятие, экономика, текст CAD и уточнения для ИИ."
      );
    }
  }
  async function applyUserTestEmptyWorkspace() {
    for (const el of Object.values(enterpriseFields)) {
      if (el) el.value = "";
    }
    await saveEnterpriseSettingsSilent().catch(() => {});
    const emptyEcoBundle = buildEmptyEcoBundle();
    applyEcoBundleToDom(emptyEcoBundle);
    suppressEconomicsServerSync = true;
    try {
      mirrorEcoEntryToWorkspaceSlots(collectEcoBundleFromDom());
    } finally {
      suppressEconomicsServerSync = false;
    }
    await persistEconomicsWorkspaceToServer();
  }
  async function applyWorkspaceProfileForUser(user) {
    updateTechProcessButtonText();
    if (suppressDemoWorkspaceDefaults || workspaceProfileAppliedForSession) return;
    workspaceProfileAppliedForSession = true;
    await loadEnterpriseSettings();
    const loadedEcoFromServer = await loadEconomicsWorkspaceFromServer();
    if (isDemoUser(user)) {
      return;
    }
    if (isUserTestUser(user)) {
      suppressDemoWorkspaceDefaults = true;
      const ent = collectEnterpriseSettings();
      const bundle = normalizeEcoBundle(collectEcoBundleFromDom());
      if (!enterpriseSettingsHasValues(ent) && !economicsBundleHasImportData(bundle)) {
        await applyUserTestEmptyWorkspace();
      }
    }
  }
  async function resetAllWorkspaceParameters() {
    if (!confirm("Сбросить все параметры предприятия, экономики, уточнений для ИИ и CAD-примера? Выбранные файлы чертежа будут откреплены.")) {
      return;
    }
    suppressDemoWorkspaceDefaults = true;
    for (const el of Object.values(enterpriseFields)) {
      if (el) el.value = "";
    }
    try {
      await api("/api/settings/enterprise", {
        method: "PUT",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({}),
      });
    } catch (_) {
    }
    applyEcoBundleToDom(buildEmptyEcoBundle());
    suppressEconomicsServerSync = true;
    try {
      mirrorEcoEntryToWorkspaceSlots(collectEcoBundleFromDom());
    } finally {
      suppressEconomicsServerSync = false;
    }
    await persistEconomicsWorkspaceToServer();
    loadProjectClarifications();
    currentProjectClarifications.length = 0;
    saveProjectClarifications();
    cadReportText = "";
    cadContextPayload = "";
    cadBridgeReportReady = false;
    renderCadReportPanel();
    if (fileInput) fileInput.value = "";
    if (cadInput) cadInput.value = "";
    if (assemblyPartsInput) assemblyPartsInput.value = "";
    if (assemblySpecInput) assemblySpecInput.value = "";
    syncAssemblyFileLabels();
    syncAnalyzeSetupStatus();
    syncAnalyzeSetupDeferredReveal();
    syncAnalyzeButton(false);
    updateRequiredCounter();
    syncSetupPreviewFromWorkspace();
    log("Все параметры рабочей области сброшены.");
  }
  async function importCsvToTextarea(input, textarea, label) {
    const file = input.files?.[0];
    if (!file) return;
    try {
      const data = await api("/api/settings/import-csv", {
        method: "POST",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({ raw: await file.text() }),
      });
      textarea.value = [textarea.value.trim(), data.text].filter(Boolean).join("\n");
      log(`CSV импортирован: ${label}`);
    } catch (e) {
      log(`CSV ${label}: ${e.message}`);
    } finally {
      input.value = "";
    }
  }
  async function loadPreviewFromServer(file) {
    setPreviewLoadingBoth("Формируем превью...");
    try {
      const fd = new FormData();
      fd.append("file", file);
      const data = await api("/api/preview", { method: "POST", body: fd, headers: authHeaders() });
      showDrawingPreviewFromSrc("data:image/png;base64," + data.preview_png_base64);
    } catch (e) {
      const msg = e.message || "Не удалось показать превью";
      if (previewPlaceholder) {
        previewPlaceholder.textContent = msg;
        previewPlaceholder.classList.remove("hidden");
      }
      if (setupPreviewPlaceholder) {
        setupPreviewPlaceholder.textContent = msg;
        setupPreviewPlaceholder.classList.remove("hidden");
      }
      log("Превью: " + e.message);
    } finally {
      if (previewImg && !previewImg.classList.contains("hidden")) {
        if (previewPlaceholder) previewPlaceholder.textContent = PLACEHOLDER_DEFAULT;
        if (setupPreviewPlaceholder) setupPreviewPlaceholder.textContent = SETUP_PREVIEW_DEFAULT;
      }
    }
  }
  function setActiveRecord(record) {
    activeRecord = record || null;
  }
  function activateTab(name) {
    const tabsRoot = workspaceTabSelect?.closest(".workspace-tabs-card") || document;
    tabsRoot.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    $("panel-" + name)?.classList.add("active");
    if (workspaceTabSelect && Array.from(workspaceTabSelect.options).some((o) => o.value === name)) {
      workspaceTabSelect.value = name;
    }
  }
  async function restoreHistoryRecord(row) {
    console.log("restore history record", row);
    setActiveRecord(row);
    lastData = {
      final_clean: row.final_clean || "",
      result_plain: row.result_text || row.final_clean || "",
      preview_png_base64: "",
      tech: row.tech_text || "",
      otk: row.otk_text || "",
      glossary: row.glossary_text || "",
      economics: row.economics_text || "",
      api_usage: row.api_usage || {},
      enterprise_settings: collectEnterpriseSettings(),
    };
    lastBaseResultPlain = lastData.result_plain || "";
    renderFormattedResult(composeResultPlain(lastBaseResultPlain) || "В этой записи нет сохраненного текста анализа.");
    cadReportText = "";
    cadContextPayload = "";
    renderCadReportPanel();
    outTech.textContent = lastData.tech;
    outOtk.textContent = lastData.otk;
    outGlossary.textContent = lastData.glossary;
    outEconomics.textContent = lastData.economics;
    outLogs.textContent += `> Открыта запись истории #${row.id}: ${row.filename} v${row.version_number}\n`;
    statusEl.textContent = `Открыта история: ${row.filename} v${row.version_number}`;
    statusEl.style.color = "var(--success)";
    activateTab("result");
    closeDrawer();
    setPreviewLoadingBoth("Загружаем чертеж из истории...");
    try {
      const preview = await api(`/api/history/${row.id}/preview`, { headers: authHeaders() });
      if (preview.preview_png_base64) {
        showDrawingPreviewFromSrc("data:image/png;base64," + preview.preview_png_base64);
      }
    } catch (e) {
      const err = "Чертеж из истории не удалось показать";
      if (previewPlaceholder) {
        previewPlaceholder.textContent = err;
        previewPlaceholder.classList.remove("hidden");
      }
      if (setupPreviewPlaceholder) {
        setupPreviewPlaceholder.textContent = err;
        setupPreviewPlaceholder.classList.remove("hidden");
      }
      log("История превью: " + e.message);
    }
    setWorkspaceMainAnalysisVisible(true);
  }
  function openDrawer(title, html, variant) {
    drawerTitle.textContent = title;
    drawerContent.innerHTML = html;
    drawer.classList.toggle("drawer-centered", variant === "centered");
    drawer.classList.remove("hidden");
  }
  function closeDrawer() {
    drawer.classList.remove("drawer-centered");
    drawer.classList.add("hidden");
  }
  async function openHistoryDrawer() {
    const data = await api("/api/history", { headers: authHeaders() });
    const rows = (data.items || [])
      .map(
        (row) =>
          `<tr data-id="${row.id}"><td>${row.id}</td><td>${row.filename}</td><td>${row.version_number}</td><td>${row.upload_date}</td><td>${row.analysis_date || ""}</td></tr>`
      )
      .join("");
    openDrawer(
      "История версий",
      `<table class="drawer-table"><thead><tr><th>ID</th><th>Файл</th><th>Версия</th><th>Дата</th><th>Анализ</th></tr></thead><tbody>${rows}</tbody></table>`,
      "centered"
    );
  }
  async function openNuancesDrawer() {
    if (!activeRecord) {
      openDrawer("Нюансы детали", "<p>Сначала выполните анализ или выберите запись из истории.</p>");
      return;
    }
    const presets = await api("/api/nuances/presets", { headers: authHeaders() }).catch(() => ({ items: [] }));
    let tags = [];
    try {
      tags = JSON.parse(activeRecord.tags_json || "[]");
    } catch (_) {}
    openDrawer(
      "Нюансы детали",
      `<p class="muted">Активная запись: #${activeRecord.id} ${activeRecord.filename}</p>
       <div class="tag-list">${(presets.items || []).map((x) => `<button type="button" class="chip" data-tag="${x.tag}" data-text="${x.text}">${x.tag}</button>`).join("")}</div>
       <label class="drawer-label">Теги<input id="drawerNuanceTags" value="${tags.join(", ")}" /></label>
       <label class="drawer-label">Нюансы<textarea id="drawerNuanceText" rows="7">${activeRecord.nuances || ""}</textarea></label>
       <button type="button" class="mini-btn" id="drawerSaveNuances">Сохранить опыт</button>
       <h3>История правок</h3><div id="drawerNuanceHistory"></div>`
    );
    const tagsInput = $("drawerNuanceTags");
    const textInput = $("drawerNuanceText");
    drawerContent.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        const existing = tagsInput.value.split(",").map((x) => x.trim()).filter(Boolean);
        if (!existing.includes(chip.dataset.tag)) existing.push(chip.dataset.tag);
        tagsInput.value = existing.join(", ");
        textInput.value = [textInput.value.trim(), chip.dataset.text].filter(Boolean).join("\n");
      });
    });
    $("drawerSaveNuances").addEventListener("click", async () => {
      const saved = await api(`/api/history/${activeRecord.id}/nuances`, {
        method: "PUT",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          nuances: textInput.value,
          tags: tagsInput.value.split(",").map((x) => x.trim()).filter(Boolean),
        }),
      });
      setActiveRecord(saved.record);
      log("Нюансы сохранены");
    });
    const history = await api(`/api/history/${activeRecord.id}/nuances`, { headers: authHeaders() }).catch(() => ({ items: [] }));
    $("drawerNuanceHistory").innerHTML = (history.items || []).map((x) => `<div class="drawer-item">${x.changed_at}: ${x.new_nuances || ""}</div>`).join("") || "Истории правок пока нет.";
  }
  async function openUsersAdminDrawer() {
    let data;
    try {
      data = await api("/api/admin/users", { headers: authHeaders() });
    } catch (e) {
      log("Админ: " + e.message);
      return;
    }
    const defLimit = Number(data.default_daily_limit) || 0;
    const rows = (data.items || [])
      .map((u) => {
        const quotaStr =
          u.daily_limit_override == null
            ? `${defLimit} (по умолч.)`
            : u.daily_limit_override < 0
              ? "безлимит"
              : String(u.daily_limit_override);
        const canDel = u.id !== currentUserId && u.is_active;
        const delCell = canDel
          ? `<button type="button" class="mini-btn danger" data-del-user="${u.id}">Отключить</button>`
          : "—";
        return `<tr>
          <td>${u.id}</td>
          <td>${escHtml(u.login)}</td>
          <td>${escHtml(u.display_name || "")}</td>
          <td>${u.is_active ? "да" : "нет"}</td>
          <td>${u.is_admin ? "да" : "нет"}</td>
          <td>${escHtml(quotaStr)}</td>
          <td>${u.used_today} / ${u.total_analyses}</td>
          <td>${fmtTs(u.last_login_at)}</td>
          <td>${fmtTs(u.last_analysis_at)}</td>
          <td>${u.login_count}</td>
          <td>${fmtTs(u.created_at)}</td>
          <td>${delCell}</td>
        </tr>`;
      })
      .join("");
    openDrawer(
      "Учётные записи",
      `<p class="drawer-hint muted">Лимит «по умолч.» = ${defLimit} запусков в сутки (настройка сервера). Отключённая учётная запись не сможет войти.</p>
      <div class="admin-users-toolbar">
        <button type="button" class="mini-btn" id="adminUsersReload">Обновить список</button>
      </div>
      <div class="admin-users-scroll">
        <table class="drawer-table admin-users-table">
          <thead><tr>
            <th>ID</th><th>Логин</th><th>Имя</th><th>Активен</th><th>Админ</th><th>Лимит/сутки</th>
            <th>Сегодня / всего</th><th>Посл. вход</th><th>Посл. анализ</th><th>Входов</th><th>Создан</th><th></th>
          </tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
      <h3 class="admin-users-form-title">Новая учётная запись</h3>
      <div class="admin-users-form">
        <label class="drawer-label">Логин<input id="adminNewLogin" autocomplete="off" /></label>
        <label class="drawer-label">Пароль<input id="adminNewPassword" type="password" autocomplete="new-password" /></label>
        <label class="drawer-label">Отображаемое имя (необяз.)<input id="adminNewName" autocomplete="off" /></label>
        <div class="drawer-label admin-quota-label">Лимит запусков в сутки</div>
        <div class="admin-quota-picker" id="adminQuotaPicker">
          <div class="admin-quota-modes" role="group" aria-label="Режим лимита">
            <button type="button" class="admin-quota-pill is-active" data-quota-mode="default" aria-pressed="true">По умолчанию <span class="admin-quota-pill-note">(${defLimit})</span></button>
            <button type="button" class="admin-quota-pill" data-quota-mode="unlimited" aria-pressed="false">Безлимит</button>
            <button type="button" class="admin-quota-pill" data-quota-mode="custom" aria-pressed="false">Свой лимит</button>
          </div>
          <div class="admin-quota-slider-block hidden" id="adminQuotaSliderBlock">
            <div class="admin-quota-slider-top">
              <span id="adminQuotaSliderValue" class="admin-quota-slider-value">10</span>
              <span class="admin-quota-slider-caption">запусков в сутки</span>
            </div>
            <input type="range" class="admin-quota-range" id="adminQuotaSlider" min="1" max="500" step="1" value="${Math.min(Math.max(defLimit, 1), 500)}" />
            <div class="admin-quota-range-ticks"><span>1</span><span>100</span><span>250</span><span>500</span></div>
          </div>
        </div>
        <label class="drawer-check"><input type="checkbox" id="adminNewIsAdmin" /> Права администратора</label>
        <button type="button" class="mini-btn" id="adminUsersCreateBtn">Создать</button>
      </div>`
    );
    const quotaSliderBlock = $("adminQuotaSliderBlock");
    const quotaSlider = $("adminQuotaSlider");
    const quotaSliderValue = $("adminQuotaSliderValue");
    const quotaPills = drawerContent.querySelectorAll(".admin-quota-pill");
    function getQuotaMode() {
      const active = drawerContent.querySelector(".admin-quota-pill.is-active");
      return active ? active.dataset.quotaMode : "default";
    }
    function setQuotaMode(mode) {
      quotaPills.forEach((btn) => {
        const on = btn.dataset.quotaMode === mode;
        btn.classList.toggle("is-active", on);
        btn.setAttribute("aria-pressed", on ? "true" : "false");
      });
      quotaSliderBlock.classList.toggle("hidden", mode !== "custom");
    }
    function syncSliderLabel() {
      quotaSliderValue.textContent = String(quotaSlider.value);
    }
    quotaPills.forEach((btn) => {
      btn.addEventListener("click", () => setQuotaMode(btn.dataset.quotaMode));
    });
    quotaSlider.addEventListener("input", syncSliderLabel);
    syncSliderLabel();
    $("adminUsersReload").addEventListener("click", () => openUsersAdminDrawer().catch((e) => log("Админ: " + e.message)));
    $("adminUsersCreateBtn").addEventListener("click", async () => {
      const loginV = ($("adminNewLogin").value || "").trim();
      const password = $("adminNewPassword").value || "";
      const display_name = ($("adminNewName").value || "").trim();
      if (loginV.length < 2) {
        log("Админ: логин не короче 2 символов");
        return;
      }
      if (password.length < 6) {
        log("Админ: пароль не короче 6 символов");
        return;
      }
      const body = { login: loginV, password, display_name: display_name || loginV, is_admin: $("adminNewIsAdmin").checked };
      const mode = getQuotaMode();
      if (mode === "unlimited") body.daily_quota = -1;
      else if (mode === "custom") {
        const n = Number(quotaSlider.value);
        if (!n || n < 1) {
          log("Админ: укажите лимит от 1");
          return;
        }
        body.daily_quota = n;
      }
      try {
        await api("/api/admin/users", {
          method: "POST",
          headers: authHeaders({ "Content-Type": "application/json" }),
          body: JSON.stringify(body),
        });
        log(`Создан пользователь: ${loginV}`);
        await openUsersAdminDrawer();
      } catch (e) {
        log("Админ: " + e.message);
      }
    });
  }
  async function openAdminDrawer() {
    const catalogs = await api("/api/directories/catalogs", { headers: authHeaders() }).catch(() => ({ items: [] }));
    const defaultCatalog = (catalogs.items || []).includes("materials")
      ? "materials"
      : (catalogs.items || [])[0] || "materials";
    const materialCols = ["№ п/п", "Материал, комплектующее", "ед. изм.", "Количество", "Цена за ед., руб."];
    const enterpriseTableCols = [
      "№ п/п",
      "Название операции",
      "Агрегат",
      "Время исп. агрегата, час",
      "Ст-ть исп агрегата, руб./час",
      "Исполнитель (специальность)",
      "Ставка, руб./час",
      "Норматив на операцию",
    ];
    let opsRows = [];
    try {
      const raw = (enterpriseFields.tool_database_text?.value || "").trim();
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.ops_table)) {
          opsRows = parsed.ops_table.map((row) => (Array.isArray(row) ? row : []));
        }
      }
    } catch (_) {}
    if (!opsRows.length) {
      opsRows = [new Array(enterpriseTableCols.length).fill("")];
    }
    const opsRowsHtml = opsRows
      .map(
        (row, rIdx) =>
          `<tr data-row="${rIdx}">${enterpriseTableCols
            .map(
              (_, cIdx) =>
                `<td><input class="enterprise-ops-input" data-col="${cIdx}" value="${escHtml(row[cIdx] ?? "")}" /></td>`
            )
            .join("")}</tr>`
      )
      .join("");
    openDrawer(
      "Текущие данные",
      `<div class="admin-users-scroll material-edit-scroll eco-table-wrap">
        <table class="drawer-table material-edit-table eco-data-table eco-materials-table">
          <thead><tr>${materialCols.map((x) => `<th>${x}</th>`).join("")}</tr></thead>
          <tbody id="drawerMaterialBody"></tbody>
        </table>
      </div>
      <div class="drawer-actions admin-enterprise-actions admin-material-actions">
        <button type="button" class="mini-btn" id="drawerMaterialAddRow">Добавить строку</button>
      </div>
      <h3>Параметры предприятия</h3>
      <div class="admin-users-scroll enterprise-ops-scroll eco-table-wrap">
        <table class="drawer-table enterprise-ops-table eco-data-table eco-materials-table">
          <thead><tr>${enterpriseTableCols.map((x) => `<th>${x}</th>`).join("")}</tr></thead>
          <tbody id="drawerEnterpriseOpsBody">${opsRowsHtml}</tbody>
        </table>
      </div>
      <div class="drawer-actions admin-enterprise-actions">
        <button type="button" class="mini-btn" id="drawerEnterpriseAddRow">Добавить строку</button>
        <button type="button" class="mini-btn" id="drawerEnterpriseSave">Сохранить параметры</button>
      </div>`,
      "centered"
    );
    function ensureMaterialEmptyRows(minRows = 3) {
      const body = $("drawerMaterialBody");
      if (!body) return;
      const current = body.querySelectorAll("tr").length;
      for (let i = current; i < minRows; i += 1) {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><input class="material-row-input" data-col="num" value="${i + 1}" /></td>
          <td><input class="material-row-input" data-col="name" /></td>
          <td><input class="material-row-input" data-col="unit" /></td>
          <td><input class="material-row-input" data-col="qty" /></td>
          <td><input class="material-row-input" data-col="price" /></td>`;
        body.appendChild(tr);
      }
    }
    async function loadRows() {
      const data = await api(`/api/directories/${encodeURIComponent(defaultCatalog)}?search=`, { headers: authHeaders() });
      const body = $("drawerMaterialBody");
      if (body) {
        body.innerHTML = (data.items || [])
          .map(
            (row, idx) => `<tr data-id="${row.id}">
              <td><input class="material-row-input" data-col="num" value="${idx + 1}" /></td>
              <td><input class="material-row-input" data-col="name" value="${escHtml(row.record_key || "")}" /></td>
              <td><input class="material-row-input" data-col="unit" value="${escHtml(row.category || "")}" /></td>
              <td><input class="material-row-input" data-col="qty" value="${escHtml(row.record_value || "")}" /></td>
              <td><input class="material-row-input" data-col="price" value="${escHtml(row.price ?? "")}" /></td>
            </tr>`
          )
          .join("");
      }
      ensureMaterialEmptyRows();
    }
    $("drawerMaterialAddRow")?.addEventListener("click", () => {
      const body = $("drawerMaterialBody");
      if (!body) return;
      const idx = body.querySelectorAll("tr").length;
      const tr = document.createElement("tr");
      tr.innerHTML = `
          <td><input class="material-row-input" data-col="num" value="${idx + 1}" /></td>
          <td><input class="material-row-input" data-col="name" /></td>
          <td><input class="material-row-input" data-col="unit" /></td>
          <td><input class="material-row-input" data-col="qty" /></td>
          <td><input class="material-row-input" data-col="price" /></td>`;
      body.appendChild(tr);
    });
    async function saveDrawerDirectoryRecords() {
      const rows = Array.from($("drawerMaterialBody")?.querySelectorAll("tr") || []);
      for (const tr of rows) {
        const name = tr.querySelector('[data-col="name"]')?.value?.trim() || "";
        const unit = tr.querySelector('[data-col="unit"]')?.value?.trim() || "";
        const qty = tr.querySelector('[data-col="qty"]')?.value?.trim() || "";
        const price = tr.querySelector('[data-col="price"]')?.value?.trim() || "";
        if (!name && !unit && !qty && !price) continue;
        await api("/api/directories/record", {
          method: "POST",
          headers: authHeaders({ "Content-Type": "application/json" }),
          body: JSON.stringify({
            catalog: defaultCatalog,
            category: unit,
            record_key: name,
            record_value: qty,
            price,
            record_id: tr.dataset.id ? Number(tr.dataset.id) : null,
          }),
        });
      }
      await loadRows();
    }
    async function saveDrawerEnterpriseParams() {
      const rows = [];
      $("drawerEnterpriseOpsBody")
        ?.querySelectorAll("tr")
        .forEach((tr) => {
          const vals = Array.from(tr.querySelectorAll("input.enterprise-ops-input")).map((input) => (input.value || "").trim());
          if (vals.some(Boolean)) rows.push(vals);
        });
      enterpriseFields.tool_database_text.value = JSON.stringify({ ops_table: rows }, null, 2);
      drawerContent.querySelectorAll("[data-drawer-enterprise-key]").forEach((node) => {
        const key = node.getAttribute("data-drawer-enterprise-key");
        if (!key || !enterpriseFields[key] || key === "tool_database_text") return;
        enterpriseFields[key].value = node.value || "";
      });
      await saveEnterpriseSettings();
    }
    $("drawerEnterpriseAddRow").addEventListener("click", () => {
      const body = $("drawerEnterpriseOpsBody");
      if (!body) return;
      const tr = document.createElement("tr");
      tr.innerHTML = enterpriseTableCols.map((_, cIdx) => `<td><input class="enterprise-ops-input" data-col="${cIdx}" /></td>`).join("");
      body.appendChild(tr);
    });
    $("drawerEnterpriseSave").addEventListener("click", async () => {
      try {
        await saveDrawerDirectoryRecords();
        await saveDrawerEnterpriseParams();
        saveActiveTemplateOverride();
        log("Параметры сохранены");
      } catch (e) {
        log("Сохранение параметров: " + (e.message || String(e)));
      }
    });
    await loadRows();
  }
  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    loginError.textContent = "";
    try {
      const data = await api("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ login: loginInput.value.trim(), password: passwordInput.value }),
      });
      setToken(data.access_token);
      passwordInput.value = "";
      history.replaceState({ spa: 1 }, "", ROUTES.workspace);
      renderSession(data);
      document.title = "Рабочая область — МГНОВЕННАЯ СМЕТА demo";
    } catch (e) {
      loginError.textContent = e.message;
    }
  });
  trainingChoiceClose?.addEventListener("click", () => {
    closeTrainingChoiceModal();
  });
  trainingChoiceSkip?.addEventListener("click", () => {
    closeTrainingChoiceModal();
  });
  trainingChoiceStart?.addEventListener("click", () => {
    closeTrainingChoiceModal();
    startTour();
  });
  tourSkip?.addEventListener("click", () => {
    stopTour();
    openAnalyzeSetupModal({ lockRequired: false });
  });
  tourPrev?.addEventListener("click", () => {
    if (!tourActive) return;
    tourIndex = Math.max(0, tourIndex - 1);
    showTourStep(tourIndex);
  });
  tourNext?.addEventListener("click", () => {
    if (!tourActive) return;
    const steps = getTourSteps();
    if (tourIndex >= steps.length - 1) {
      steps[tourIndex]?.after?.();
      stopTour();
      return;
    }
    tourIndex += 1;
    showTourStep(tourIndex);
  });
  window.addEventListener("keydown", (e) => {
    if (!tourActive) return;
    if (e.key === "Escape") {
      e.preventDefault();
      stopTour();
      openAnalyzeSetupModal({ lockRequired: false });
    } else if (e.key === "ArrowRight" || e.key === "Enter") {
      tourNext?.click();
    } else if (e.key === "ArrowLeft") {
      tourPrev?.click();
    }
  });
  window.addEventListener("resize", () => {
    refreshTourSpotlight();
  });
  $("authAdminEntry")?.addEventListener("click", () => {
    resetAuthPanelToLogin();
    if (loginError) {
      loginError.textContent =
        "Права администратора назначаются владельцем демо. Используйте учётную запись с флагом администратора или обратитесь в поддержку.";
    }
    loginInput?.focus();
  });
  logoutBtn.addEventListener("click", performLogout);
  btnSidebarAskQuestion?.addEventListener("click", () => {
    window.open("/static/support.html", "_blank", "noopener,noreferrer");
  });
  userProfileModal?.addEventListener("click", (event) => {
    if (event.target === userProfileModal) closeUserProfileModal();
  });
  $("userProfileModalClose")?.addEventListener("click", closeUserProfileModal);
  workspaceUserName?.addEventListener("click", () => {
    openUserProfileModal();
  });
  btnBackHome?.addEventListener("click", async () => {
    try {
      const me = await api("/api/me", { headers: authHeaders() });
      renderSession(me);
    } catch (_) {
    }
  });
  workspaceToolsToggle?.addEventListener("click", () => {
    workspaceTools?.classList.toggle("collapsed");
    const collapsed = workspaceTools?.classList.contains("collapsed");
    workspaceBody?.classList.toggle("tools-collapsed", collapsed);
    if (workspaceToolsToggle) {
      workspaceToolsToggle.textContent = collapsed ? "›" : "‹";
      workspaceToolsToggle.setAttribute("aria-expanded", collapsed ? "false" : "true");
      workspaceToolsToggle.setAttribute(
        "aria-label",
        collapsed ? "Развернуть боковое меню" : "Свернуть боковое меню",
      );
    }
  });
  btnPreviewFiles?.addEventListener("click", () => {
    openAnalyzeSetupModal({ lockRequired: false });
  });
  btnExportCenter?.addEventListener("click", () => {
    openExportModal();
  });
  exportModalClose?.addEventListener("click", closeExportModal);
  exportModal?.addEventListener("click", (event) => {
    if (event.target === exportModal) closeExportModal();
  });
  askAiHistory?.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-askai-del]");
    if (!btn) return;
    const idx = Number(btn.getAttribute("data-askai-del"));
    if (!Number.isFinite(idx)) return;
    currentProjectClarifications.splice(idx, 1);
    saveProjectClarifications();
    openAskAiModal();
  });
  exportWord?.addEventListener("click", () => {
    closeExportModal();
    btnWord.click();
  });
  exportExcel?.addEventListener("click", () => {
    closeExportModal();
    btnExcel.click();
  });
  exportTdTk?.addEventListener("click", () => {
    closeExportModal();
    btnTdTk.click();
  });
  exportEstd?.addEventListener("click", () => {
    closeExportModal();
    btnTdTk.click();
  });
  exportNorm?.addEventListener("click", () => {
    closeExportModal();
    btnNorm.click();
  });
  exportTcp?.addEventListener("click", () => {
    closeExportModal();
    btnTcp.click();
  });
  exportPlannedCalc?.addEventListener("click", () => {
    closeExportModal();
    void openPlannedCalcModal();
  });
  $("plannedCalcModalClose")?.addEventListener("click", () => closePlannedCalcModal());
  $("plannedCalcModal")?.addEventListener("click", (event) => {
    if (event.target === $("plannedCalcModal")) closePlannedCalcModal();
  });
  $("plannedCalcPreviewWarnCancel")?.addEventListener("click", () => closePlannedCalcPreviewWarn());
  $("plannedCalcPreviewWarnContinue")?.addEventListener("click", () => {
    void confirmPlannedCalcPreviewFromEconomics();
  });
  $("plannedCalcPreviewWarnModal")?.addEventListener("click", (event) => {
    if (event.target === $("plannedCalcPreviewWarnModal")) closePlannedCalcPreviewWarn();
  });
  $("plannedCalcSave")?.addEventListener("click", () => {
    syncPlannedCalcFromInputs();
    setEcoRawStorageEntry(collectEcoBundleFromDom());
    log("Плановая калькуляция сохранена в проект");
    plannedCalcTableReadOnly = false;
    $("plannedCalcModalIntro")?.classList.add("hidden");
    $("plannedCalcModal")?.classList.add("hidden");
    $("plannedCalcModal")?.setAttribute("aria-hidden", "true");
  });
  $("plannedCalcExportExcel")?.addEventListener("click", async () => {
    if (!lastPlannedCalcExportPayload || lastPlannedCalcExportPayload.v !== 3) {
      log(
        plannedCalcPreviewMode
          ? "Нет данных для экспорта предпросмотра."
          : "Сначала дождитесь заполнения калькуляции из отчёта ИИ."
      );
      return;
    }
    try {
      await downloadPost(
        "/api/export/planned-calculation",
        { planned_calc: lastPlannedCalcExportPayload },
        "planned_calculation.xlsx"
      );
      log("Скачан файл плановой калькуляции (Excel).");
    } catch (e) {
      log(String(e.message || e));
    }
  });
  setupDrawingBtn?.addEventListener("click", () => {
    if (analyzeSetupRequiredLocked) return;
    fileInput.click();
  });
  window.addEventListener("dragover", (e) => { e.preventDefault(); }, false);
  window.addEventListener("drop", (e) => { e.preventDefault(); }, false);
  if (setupDrawingDropzone) {
    let dndDepth = 0;
    ["dragenter", "dragover"].forEach((evtName) => {
      setupDrawingDropzone.addEventListener(evtName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.dataTransfer) {
          e.dataTransfer.dropEffect = "copy";
        }
        if (evtName === "dragenter") dndDepth++;
        setupDrawingDropzone.classList.add("is-dragover");
      });
    });
    ["dragleave", "dragend"].forEach((evtName) => {
      setupDrawingDropzone.addEventListener(evtName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dndDepth = Math.max(0, dndDepth - 1);
        if (dndDepth === 0) {
          setupDrawingDropzone.classList.remove("is-dragover");
        }
      });
    });
    setupDrawingDropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      e.stopPropagation();
      dndDepth = 0;
      setupDrawingDropzone.classList.remove("is-dragover");
      if (analyzeSetupRequiredLocked) return;
      const dt = e.dataTransfer;
      if (dt && dt.files && dt.files.length > 0) {
        currentTechProcess = "auto";
        setAssemblyMode(false, "auto");
        updateTechProcessButtonText();
        const droppedFile = dt.files[0];
        try {
          const transfer = new DataTransfer();
          transfer.items.add(droppedFile);
          fileInput.files = transfer.files;
          fileInput.dispatchEvent(new Event("change", { bubbles: true }));
          log(`Файл чертежа загружен перетаскиванием мыши: ${droppedFile.name}`);
        } catch (err) {
          fileInput.files = dt.files;
          fileInput.dispatchEvent(new Event("change", { bubbles: true }));
        }
      }
    });
  }
  setupCadBtn?.addEventListener("click", () => {
    if (analyzeSetupRequiredLocked) return;
    cadInput?.click();
  });
  setupEnterpriseBtn?.addEventListener("click", async () => {
    try {
      await openAdminDrawer();
    } catch (e) {
      log("Параметры предприятия: " + (e.message || String(e)));
    }
  });
  setupErpBtn?.addEventListener("click", () => {
    erpReturnToAnalyzeSetup = true;
    openErpIntegrationModal();
  });
  const PARAM_TEMPLATES_STORAGE_KEY = "smart_engineer_custom_param_templates_v1";
  const ACTIVE_PARAM_TEMPLATE_STORAGE_KEY = "smart_engineer_active_param_template_id";
  const PARAM_TEMPLATE_OVERRIDES_STORAGE_KEY = "smart_engineer_template_overrides_v2";
  const BUILTIN_PARAM_TEMPLATES = [
    {
      id: "at_verification",
      name: "Шаблон для проверки - АТ",
      tag: "Базовый профиль",
      description: "Профиль предприятия (АТ): раскрой листа, лазерная резка, токарные и фрезерные ОЦ с ЧПУ, слесарная обработка и контроль ОТК.",
      isBuiltin: true,
      data: {
        enterprise: {
          labor_cost_per_hour: "1350.00",
          employee_fot_per_month: "135000.00",
          working_hours_per_month: "168.0",
          default_material_price_per_kg: "450.00",
          tool_cost_per_part: "185.00",
          consumables_cost_per_part: "95.00",
          overhead_percent: "120",
          batch_size: "50",
          series_size: "250",
          material_prices_text: "Сталь 45 ГОСТ 1050-2013\t280.00\nСталь 40Х ГОСТ 4543-2016\t340.00\nСталь 12Х18Н10Т ГОСТ 5632-2014\t890.00\nСталь 09Г2С ГОСТ 19281-2014\t210.00\nАлюминиевый сплав Д16Т / АД31Т ГОСТ 4784-97\t720.00\nЛатунь ЛС59-1 ГОСТ 15527-2004\t850.00\nБронза БрАЖ9-4 ГОСТ 18175-78\t1150.00\nТитан ВТ1-0 ГОСТ 19807-91\t3200.00",
          tool_database_text: JSON.stringify({
            ops_table: [
              ["1", "Лазерная резка листового проката с ЧПУ", "Оптоволоконный станок лазерной резки 3 кВт", "0.10", "3200.00", "Оператор лазерных установок с ЧПУ 4 разряда", "1350.00", "Стол 1500х3000 мм, сталь до 16 мм, алюминий до 10 мм"],
              ["2", "Гибка листового проката на ЧПУ", "Листогибочный пресс с ЧПУ", "0.15", "2100.00", "Оператор листогибочного пресса 4 разряда", "1250.00", "Усилие 100 т, длина гиба до 2500 мм"],
              ["3", "Заготовительно-раскройная (ленточнопильная)", "Ленточнопильный станок Pilous ARG 250 plus", "0.25", "850.00", "Станочник-распиловщик 3 разряда", "1100.00", "Ø до 250 мм (круг, труба, профиль)"],
              ["4", "Токарная с ЧПУ (черновая и чистовая)", "Токарный ОЦ DMG MORI CTX 310 ecoline", "0.40", "2400.00", "Оператор станков с ЧПУ 5 разряда", "1450.00", "Ø до 200 мм, L до 450 мм"],
              ["5", "Фрезерная 3D обработка с ЧПУ", "Фрезерный 3-осевой ОЦ Haas VF-2SS", "0.50", "2800.00", "Фрезеровщик-наладчик ЧПУ 6 разряда", "1600.00", "Стол 762х406 мм, перемещения 762х406х508 мм"],
              ["6", "Сверлильно-резьбонарезная", "Вертикально-сверлильный станок 2С132", "0.20", "750.00", "Сверловщик 4 разряда", "1150.00", "Макс. диаметр сверления до 32 мм"],
              ["7", "Термическая обработка (при необходимости по КД)", "Электропечь камерная СНОЛ 80/12", "0.80", "1650.00", "Термист 5 разряда", "1300.00", "Закалка, отпуск, нормализация"],
              ["8", "Шлифовальная (при Ra <= 1.6 или посадках)", "Круглошлифовальный станок 3У10В", "0.35", "1900.00", "Шлифовщик 5 разряда", "1400.00", "Прецизионное шлифование"],
              ["9", "Слесарная зачистка кромок, снятие фасок, маркировка", "Слесарный верстак / галтовочный барабан", "0.10", "500.00", "Слесарь МСР 3 разряда", "1050.00", "Снятие заусенцев, притупление кромок"],
              ["10", "Технический контроль ОТК", "Участок ОТК / КИМ Aberlink Axiom too", "0.10", "2200.00", "Контролер ОТК 6 разряда", "1350.00", "Выборочный / сплошной контроль по КД"]
            ]
          }, null, 2)
        },
        economics: {
          v: 3,
          mode: "file_manual",
          fileLabel: "Шаблон для проверки - АТ",
          hasVat: false,
          tables: {
            norms: {
              salary_main: "135000.00",
              add_salary: "10.0",
              insurance: "30.2",
              accident: "0.2",
              overhead_prod: "120.0",
              overhead_admin: "85.0",
              overhead_mgmt: "45.0",
              transport: "6.0",
              commercial: "4.5",
              profit_ext: "3.0",
              profit_own: "25.0"
            },
            materials: {
              form4: {
                section1: [
                  { name: "Круг горячекатаный Ø65 мм Сталь 40Х ГОСТ 4543-2016", unit: "кг", qty: "1.85", price: "340.00", sum: "629.00" },
                  { name: "СОЖ Blaser Swisslube Blasocut 2000 Universal", unit: "кг", qty: "0.15", price: "650.00", sum: "97.50" }
                ],
                section2: [
                  { name: "Пластина токарная Sandvik Coromant CNMG 120408", unit: "шт", qty: "0.20", price: "950.00", sum: "190.00" },
                  { name: "Фреза монолитная концевая Ø10 z=4 TiAlN", unit: "шт", qty: "0.05", price: "3200.00", sum: "160.00" }
                ]
              },
              form5: [
                { name: "Стандартная групповая упаковка (пакет / коробка)", unit: "шт", qty: "1.00", price: "15.00", sum: "15.00" },
                { name: "Индивидуальный деревянный ложемент ГОСТ 2991 (справочно — только для крупных/прецизионных узлов)", unit: "шт", qty: "0.00", price: "450.00", sum: "0.00" }
              ],
              form6: [
                { name: "Стружка/обрезь возвратная (вычитается при наличии)", unit: "кг", qty: "0.00", price: "24.00", sum: "0.00" }
              ]
            },
            labor: {
              salary: [
                { op_name: "Лазерная резка листового проката с ЧПУ", category: "Оператор лазерных установок 4 разряда", rate: "1350.00", time_norm: "0.05", sum: "67.50" },
                { op_name: "Токарная / фрезерная обработка на станках с ЧПУ", category: "Оператор станков с ЧПУ 5 разряда", rate: "1450.00", time_norm: "0.50", sum: "725.00" },
                { op_name: "Слесарная зачистка и маркировка", category: "Слесарь МСР 3 разряда", rate: "1050.00", time_norm: "0.05", sum: "52.50" }
              ],
              form7: [
                { name: "Химическое оксидирование Хим.Окс.прм (справочно — только если указано в КД)", unit: "усл", qty: "0.00", price: "280.00", sum: "0.00", vat: "без НДС" }
              ]
            },
            services: [
              { name: "Ультразвуковой контроль УЗК (справочно — только при требовании в ТТ чертежа)", unit: "компл", qty: "0.00", price: "1500.00", sum: "0.00", vat: "без НДС" }
            ],
            planned_calc: {
              product_name: "Расчёт по чертежу детали",
              calc_unit: "1 шт.",
              tech_docs: "По загруженной КД",
              totals: {}
            }
          }
        }
      }
    },
    {
    "id": "default_verification",
    "name": "Производственный профиль (Базовый)",
    "tag": "Базовый профиль",
    "description": "Базовый производственно-экономический профиль: станочный парк ЧПУ и универсального оборудования, ставки, нормативы и справочники.",
    "isBuiltin": true,
    "data": {
        "enterprise": {
            "labor_cost_per_hour": "700.00",
            "employee_fot_per_month": "87043.00",
            "working_hours_per_month": "168.0",
            "default_material_price_per_kg": "400.00",
            "tool_cost_per_part": "150.00",
            "consumables_cost_per_part": "50.00",
            "overhead_percent": "360.0",
            "batch_size": "50",
            "series_size": "100",
            "material_prices_text": "Сталь 3: 400.00\\nСталь 10: 400.00\\nСталь 20: 400.00\\nСталь 35: 400.00\\nСталь 40Х: 400.00\\nСталь 45: 400.00\\n09Г2С: 400.00\\n30ХГСА: 400.00\\nОрг. Стекло СО 95-К: 500.00\\nПА6-МГ: 500.00\\nУ10А: 540.00\\nУ12А: 540.00\\n9ХС: 540.00\\n40Г: 540.00\\n62С2ВА: 540.00\\n65Г: 540.00\\nПА 6-211-ДС: 600.00\\n12ХН3А: 720.00\\n38Х2МЮА: 720.00\\n40Х2Н2Ма: 720.00\\n35ХМ: 720.00\\nХ12М: 720.00\\nХ12МФ: 720.00\\nХ12Ф1: 720.00\\n12Х13: 1080.00\\n20Х13: 1080.00\\n30Х13: 1080.00\\n40Х13: 1080.00\\nФторопласт 4: 1200.00\\n14Х17Н2: 1440.00\\n03Х17Н4М3: 1440.00\\n95Х18: 1440.00\\n12Х18Н9Т: 1440.00\\n12Х18Н10Т: 1440.00\\n07Х16Н6: 1440.00\\n20Х17Н2: 1440.00\\nД16Т: 1440.00\\nАМг2: 1440.00\\nАМг3: 1440.00\\nАД31Т: 1440.00\\nАК4-1: 1440.00\\nВ95: 1800.00\\nАМг5: 1800.00\\nАМг6: 1800.00\\nАК-8: 1800.00\\nМедь М1: 1800.00\\nМедь М2: 1800.00\\nВ95: 1800.00\\n13Х11Н2В2МФ: 3100.00\\nБрАЖН10-4-4: 3600.00\\nБрАЖН9-4-4: 3600.00\\nВТ1: 5400.00\\nВТ3: 5400.00\\nВТ6: 5400.00\\nВТ10: 5400.00\\nР6М5: 4500.00\\nБрБ2: 14400.00",
            "tool_database_text": "{\n  \"ops_table\": [\n    [\n      \"1\",\n      \"Токарная обработка с ЧПУ\",\n      \"Hannsa YTH-8700\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Ø320мм, L=650мм (1)\"\n    ],\n    [\n      \"2\",\n      \"Токарно-фрезерная обработка с ЧПУ\",\n      \"SMEC SL2500LM\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Ø405мм, L=1004мм (1)\"\n    ],\n    [\n      \"3\",\n      \"Токарная обработка с ЧПУ\",\n      \"LYNX 2105LY\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Ø300мм, L=510мм (1)\"\n    ],\n    [\n      \"4\",\n      \"Фрезерная обработка с ЧПУ\",\n      \"MACO T5\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Размер стола 620х420 мм; Перемещение по осям Х-500 мм, Y-400 мм, Z-300 мм (2)\"\n    ],\n    [\n      \"5\",\n      \"Фрезерная обработка с ЧПУ\",\n      \"Priminer V11L с ЧПУ Siemens 828D (3-х осевой)\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Размер стола 1200х600 мм; Перемещение по осям Х-1100 мм, Y-600 мм, Z-600 мм (2)\"\n    ],\n    [\n      \"6\",\n      \"Фрезерная обработка с ЧПУ\",\n      \"Priminer V11L с ЧПУ Siemens 828D (4-х осевой)\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Размер стола 1200х600 мм; Перемещение по осям Х-1100 мм, Y-600 мм, Z-600 мм (2)\"\n    ],\n    [\n      \"7\",\n      \"Фрезерная обработка с ЧПУ\",\n      \"Acumen 660 с ЧПУ Siemens 828D\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Размер стола 900х520 мм; Перемещение по осям Х-660 мм, Y-520мм, Z-560 мм (2)\"\n    ],\n    [\n      \"8\",\n      \"Фрезерная обработка с ЧПУ\",\n      \"VP1167-М\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Размер стола 1200х600 мм; Макс. вес заготовки до 800 кг (2)\"\n    ],\n    [\n      \"9\",\n      \"Фрезерная обработка с ЧПУ\",\n      \"VMC 1160\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор/наладчик ЧПУ\",\n      \"1500.00\",\n      \"Размер стола 1200х600 мм; Перемещение по осям Х-1100 мм, Y-600 мм, Z-600 мм; Макс. вес заготовки до 1000 кг (2)\"\n    ],\n    [\n      \"10\",\n      \"Электроэрозионная обработка (молибденовая проволока)\",\n      \"ДК7755-МЕ12\",\n      \"1.00\",\n      \"2500.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 1000х650 мм; Перемещение по осям Х-550 мм, Y-630мм, Z-500мм (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"11\",\n      \"Электроэрозионная обработка (молибденовая проволока)\",\n      \"Kingred KD400ZL\",\n      \"1.00\",\n      \"2500.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 800х520 мм; Перемещение по осям Х-320 мм, Y-400 мм, Z-295 мм;  Макс. размеры заготовки 435х650х280 мм, вес до 400 кг (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"12\",\n      \"Электроэрозионная обработка (молибденовая проволока)\",\n      \"Kingred KD500ZL\",\n      \"1.00\",\n      \"2500.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 800х520 мм; Перемещение по осям Х-400 мм, Y-500 мм, Z-300 мм (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"13\",\n      \"Электроэрозионная прошивная обработка\",\n      \"CHMER A6040L с генератором тока 75N\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 800х500 мм; Перемещение по осям Х-600 мм, Y-400 мм, Z-350 мм; Макс. вес заготовки до 1500 кг (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"14\",\n      \"Электроэрозионная прошивная обработка\",\n      \"CHMER CM434-C\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 650х400 мм; Перемещение по осям Х-400 мм, Y-300 мм, Z-350 мм; Макс. вес заготовки до 1000 кг (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"15\",\n      \"Электроэрозионная прошивная обработка (супердрель)\",\n      \"D703\",\n      \"1.00\",\n      \"3000.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 425х325 мм; Перемещение по осям Х-370 мм, Y-270 мм, Z-350 мм; Макс. вес заготовки до 200 кг (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"16\",\n      \"Электроэрозионная обработка (латунная проволока)\",\n      \"CWE430L\",\n      \"1.00\",\n      \"4500.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 725х600 мм; Перемещение по осям Х-400 мм, Y-300 мм, Z-220 мм; Макс. габариты заготовки 725х600х215 мм; Макс. вес заготовки до 350 кг (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"17\",\n      \"Электроэрозионная обработка (латунная проволока)\",\n      \"CWE640L\",\n      \"1.00\",\n      \"4500.00\",\n      \"Оператор электроэрозионных станков\",\n      \"1500.00\",\n      \"Размер стола 910х700 мм; Перемещение по осям Х-600 мм, Y-400 мм, Z-300 мм; Макс. габариты заготовки 910х700х295 мм; Макс. вес заготовки до 450 кг (2 смены по 12 ч. (3/3 дня))\"\n    ],\n    [\n      \"18\",\n      \"Круглая шлифовка универсальная\",\n      \"KELENBERGER 457/1923\",\n      \"1.00\",\n      \"3000.00\",\n      \"Шлифовщик\",\n      \"1200.00\",\n      \"Ø400 мм, L=1000 мм Макс. вес заготовки до 150 кг (1)\"\n    ],\n    [\n      \"19\",\n      \"Круглая шлифовка универсальная\",\n      \"GU42x60S PALMARY MACHINERY\",\n      \"1.00\",\n      \"3000.00\",\n      \"Шлифовщик\",\n      \"1200.00\",\n      \"Ø420 мм, L=600 мм Макс. вес заготовки до 150 кг (1)\"\n    ],\n    [\n      \"20\",\n      \"Плоская шлифовка универсальная\",\n      \"М716/HZ\",\n      \"1.00\",\n      \"2500.00\",\n      \"Шлифовщик\",\n      \"1200.00\",\n      \"Размер стола 1250х630 мм; Макс. вес заготовки до 1000 кг (1)\"\n    ],\n    [\n      \"21\",\n      \"Плоская шлифовка универсальная\",\n      \"М7140Н\",\n      \"1.00\",\n      \"2500.00\",\n      \"Шлифовщик\",\n      \"1200.00\",\n      \"Размер стола 400х1000 мм; Макс. габариты заготовки 400х1000х400 мм Макс. вес заготовки до 624 кг (1)\"\n    ],\n    [\n      \"22\",\n      \"Плоская шлифовка универсальная\",\n      \"3Л722В\",\n      \"1.00\",\n      \"2500.00\",\n      \"Шлифовщик\",\n      \"1200.00\",\n      \"Размеры заготовки 1250х400х400 мм;  Вес заготовки до 600 кг; Размеры заготовки на магнитной плите 1250х400х280 мм;  Вес заготовки на магнитной плите до 400 кг; (1)\"\n    ],\n    [\n      \"23\",\n      \"Плоская шлифовка универсальная\",\n      \"3Г71М\",\n      \"1.00\",\n      \"2500.00\",\n      \"Шлифовщик\",\n      \"1200.00\",\n      \"Размер стола 630х200 мм; (1)\"\n    ],\n    [\n      \"24\",\n      \"Токарная обработка универсальная\",\n      \"16К20\",\n      \"1.00\",\n      \"2500.00\",\n      \"Токарь\",\n      \"1200.00\",\n      \"Ø400 мм, L=1500 мм Макс. вес заготовки до 1300 кг (1)\"\n    ],\n    [\n      \"25\",\n      \"Токарная обработка универсальная\",\n      \"ИЖ-250\",\n      \"1.00\",\n      \"2500.00\",\n      \"Токарь\",\n      \"1200.00\",\n      \"Ø250 мм, L=500 мм (1)\"\n    ],\n    [\n      \"26\",\n      \"Токарная обработка универсальная\",\n      \"1М63Б\",\n      \"1.00\",\n      \"2500.00\",\n      \"Токарь\",\n      \"1200.00\",\n      \"Ø630 мм, L=2800 мм (1)\"\n    ],\n    [\n      \"27\",\n      \"Фрезерная обработка универсальная\",\n      \"Fritz heckert\",\n      \"1.00\",\n      \"2500.00\",\n      \"Фрезеровщик\",\n      \"1200.00\",\n      \"Размер стола 1600х400 мм; Перемещение по осям Х-1200 мм, Y-450 мм, Z-425 мм; Макс. вес заготовки до 1500 кг (1)\"\n    ],\n    [\n      \"28\",\n      \"Фрезерная обработка универсальная\",\n      \"6Т13\",\n      \"1.00\",\n      \"2500.00\",\n      \"Фрезеровщик\",\n      \"1200.00\",\n      \"Размер стола 1700х400 мм; Перемещение по осям Х-900 мм, Y-315 мм, Z-385 мм (1)\"\n    ],\n    [\n      \"29\",\n      \"Координатно-расточная обработка\",\n      \"2Е440А\",\n      \"1.00\",\n      \"2500.00\",\n      \"Токарь-расточник\",\n      \"1200.00\",\n      \"Размер стола 710х400 мм; Макс. вес заготовки до 320 кг (1)\"\n    ],\n    [\n      \"30\",\n      \"Горизонтально-расточная обработка\",\n      \"Dixi\",\n      \"1.00\",\n      \"2500.00\",\n      \"Токарь-расточник\",\n      \"1200.00\",\n      \"Размер стола 800х1000 мм; Перемещение по осям Х-750 мм, Y-660 мм, Z-750 мм (1)\"\n    ]\n  ]\n}"
        },
        "economics": {
            "v": 3,
            "mode": "file_manual",
            "fileLabel": "Производственный профиль (Базовый)",
            "hasVat": false,
            "tables": {
                "norms": {
                    "salary_main": "87043.00",
                    "add_salary": "1.5",
                    "insurance": "30.0",
                    "accident": "0.2",
                    "overhead_prod": "360.0",
                    "overhead_admin": "134.0",
                    "overhead_mgmt": "10.0",
                    "transport": "5.0",
                    "commercial": "5.0",
                    "profit_ext": "5.0",
                    "profit_own": "20.0"
                },
                "materials": {
                    "form4": {
                        "section1": [
                            {
                                "name": "Круг Сталь 40Х ГОСТ 4543-2016",
                                "unit": "кг",
                                "qty": "1.00",
                                "price": "400.00",
                                "sum": "400.00"
                            },
                            {
                                "name": "Круг Сталь 20 ГОСТ 1050-2013",
                                "unit": "кг",
                                "qty": "1.00",
                                "price": "400.00",
                                "sum": "400.00"
                            },
                            {
                                "name": "Пруток Д16Т ГОСТ 21488-97",
                                "unit": "кг",
                                "qty": "1.00",
                                "price": "1440.00",
                                "sum": "1440.00"
                            },
                            {
                                "name": "Круг 12Х18Н10Т ГОСТ 5949-2018",
                                "unit": "кг",
                                "qty": "1.00",
                                "price": "1440.00",
                                "sum": "1440.00"
                            },
                            {
                                "name": "Пруток АМг6 ГОСТ 21488-97",
                                "unit": "кг",
                                "qty": "1.00",
                                "price": "1800.00",
                                "sum": "1800.00"
                            },
                            {
                                "name": "Пруток титановый ВТ6 ГОСТ 26492",
                                "unit": "кг",
                                "qty": "1.00",
                                "price": "5400.00",
                                "sum": "5400.00"
                            },
                            {
                                "name": "Круг бронзовый БрБ2 ГОСТ 15835",
                                "unit": "кг",
                                "qty": "1.00",
                                "price": "14400.00",
                                "sum": "14400.00"
                            }
                        ],
                        "section2": [
                            {
                                "name": "Пластины токарные сменные (СМП) CNMG/WNMG/DNMG",
                                "unit": "шт",
                                "qty": "1.00",
                                "price": "575.00",
                                "sum": "575.00"
                            },
                            {
                                "name": "Фрезы концевые твердосплавные D6-20",
                                "unit": "шт",
                                "qty": "0.10",
                                "price": "3500.00",
                                "sum": "350.00"
                            },
                            {
                                "name": "Сверла монолитные твердосплавные / метчики",
                                "unit": "шт",
                                "qty": "0.10",
                                "price": "1500.00",
                                "sum": "150.00"
                            },
                            {
                                "name": "Проволока латунная 0.25 мм (катушка 11000 м)",
                                "unit": "шт",
                                "qty": "0.01",
                                "price": "15000.00",
                                "sum": "150.00"
                            },
                            {
                                "name": "Проволока молибденовая 0.18 мм (катушка 2000 м)",
                                "unit": "шт",
                                "qty": "0.01",
                                "price": "10000.00",
                                "sum": "100.00"
                            },
                            {
                                "name": "СОЖ и смазочно-охлаждающие жидкости",
                                "unit": "кг",
                                "qty": "0.20",
                                "price": "450.00",
                                "sum": "90.00"
                            }
                        ]
                    },
                    "form5": [
                        {
                            "name": "Технологическая тара / индивидуальная упаковка детали",
                            "unit": "шт",
                            "qty": "1.00",
                            "price": "250.00",
                            "sum": "250.00"
                        }
                    ],
                    "form6": [
                        {
                            "name": "Стружка металлическая возвратная (вычитается)",
                            "unit": "кг",
                            "qty": "0.50",
                            "price": "25.00",
                            "sum": "-12.50"
                        }
                    ]
                },
                "labor": {
                    "salary": [
                        {
                            "work": "Токарная обработка с ЧПУ",
                            "worker": "Оператор/наладчик ЧПУ",
                            "labor_mm": "0.05",
                            "cost_mm": "87043.00",
                            "note": "Hannsa YTH-8700, SMEC, LYNX"
                        },
                        {
                            "work": "Фрезерная обработка с ЧПУ",
                            "worker": "Оператор/наладчик ЧПУ",
                            "labor_mm": "0.05",
                            "cost_mm": "87043.00",
                            "note": "MACO T5, Priminer V11L, Acumen 660"
                        },
                        {
                            "work": "Электроэрозионная обработка проволочная",
                            "worker": "Оператор электроэрозионных станков",
                            "labor_mm": "0.08",
                            "cost_mm": "87043.00",
                            "note": "ДК7755-МЕ12, Kingred KD400/500, CWE430L"
                        },
                        {
                            "work": "Электроэрозионная прошивная обработка",
                            "worker": "Оператор электроэрозионных станков",
                            "labor_mm": "0.05",
                            "cost_mm": "87043.00",
                            "note": "CHMER A6040L, CM434-C, супердрель D703"
                        },
                        {
                            "work": "Круглая / плоская шлифовка",
                            "worker": "Шлифовщик 5 разряда",
                            "labor_mm": "0.03",
                            "cost_mm": "87043.00",
                            "note": "KELENBERGER, PALMARY, М716, 3Л722В"
                        },
                        {
                            "work": "Токарная / фрезерная универсальная",
                            "worker": "Токарь/Фрезеровщик",
                            "labor_mm": "0.04",
                            "cost_mm": "87043.00",
                            "note": "16К20, ИЖ-250, 6Т13, Fritz Heckert"
                        },
                        {
                            "work": "Координатно / горизонтально-расточная",
                            "worker": "Токарь-расточник",
                            "labor_mm": "0.03",
                            "cost_mm": "87043.00",
                            "note": "2Е440А, Dixi"
                        },
                        {
                            "work": "Слесарная зачистка и маркировка",
                            "worker": "Слесарь МСР 3 разряда",
                            "labor_mm": "0.02",
                            "cost_mm": "87043.00",
                            "note": "Слесарный участок"
                        },
                        {
                            "work": "Технический контроль ОТК",
                            "worker": "Контролер ОТК 6 разряда",
                            "labor_mm": "0.02",
                            "cost_mm": "87043.00",
                            "note": "Контрольно-измерительный участок"
                        }
                    ],
                    "form7": [
                        {
                            "name": "Термическая обработка (закалка+отпуск)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "400.00",
                            "sum": "400.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Термическая обработка (в вакууме)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "550.00",
                            "sum": "550.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Покрытие (цинком)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "400.00",
                            "sum": "400.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Покрытие (анодирование)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "400.00",
                            "sum": "400.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Покрытие (оксидирование)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "400.00",
                            "sum": "400.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Покрытие (фосфатирование)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "400.00",
                            "sum": "400.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Покрытие (хром)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "1400.00",
                            "sum": "1400.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Покрытие (никель)",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "1400.00",
                            "sum": "1400.00",
                            "vat": "без НДС"
                        },
                        {
                            "name": "Раскрой листового проката",
                            "unit": "усл",
                            "qty": "1.00",
                            "price": "250.00",
                            "sum": "250.00",
                            "vat": "без НДС"
                        }
                    ]
                },
                "services": [
                    {
                        "name": "Ультразвуковой контроль",
                        "unit": "компл",
                        "qty": "1.00",
                        "price": "7500.00",
                        "sum": "7500.00",
                        "vat": "без НДС"
                    },
                    {
                        "name": "Люминисцентный контроль",
                        "unit": "компл",
                        "qty": "1.00",
                        "price": "1000.00",
                        "sum": "1000.00",
                        "vat": "без НДС"
                    },
                    {
                        "name": "Магнитно-порошковая дефектоскопия",
                        "unit": "компл",
                        "qty": "1.00",
                        "price": "1000.00",
                        "sum": "1000.00",
                        "vat": "без НДС"
                    }
                ],
                "planned_calc": {
                    "product_name": "Деталь машиностроительная (базовый профиль)",
                    "calc_unit": "1 шт.",
                    "tech_docs": "Чертеж заказчика / ТУ предприятия",
                    "totals": {}
                }
            }
        }
    }
}
  ];
  let returnToCreateTemplateModal = false;
  function getAllParamTemplates() {
    let custom = [];
    try {
      const raw = localStorage.getItem(PARAM_TEMPLATES_STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) custom = parsed;
      }
    } catch (_) {}
    let overrides = {};
    try {
      const rawO = localStorage.getItem(PARAM_TEMPLATE_OVERRIDES_STORAGE_KEY);
      if (rawO) overrides = JSON.parse(rawO) || {};
    } catch (_) {}
    const builtinsWithOverrides = BUILTIN_PARAM_TEMPLATES.map((t) => {
      if (overrides[t.id]) {
        return {
          ...t,
          data: {
            enterprise: overrides[t.id].enterprise || t.data.enterprise,
            economics: overrides[t.id].economics || t.data.economics
          }
        };
      }
      return t;
    });
    const customWithOverrides = custom.map((t) => {
      if (overrides[t.id]) {
        return {
          ...t,
          data: {
            enterprise: overrides[t.id].enterprise || t.data.enterprise,
            economics: overrides[t.id].economics || t.data.economics
          }
        };
      }
      return t;
    });
    return [...builtinsWithOverrides, ...customWithOverrides];
  }
  function saveActiveTemplateOverride() {
    try {
      const activeId = getActiveParamTemplateId();
      if (!activeId) return;
      let overrides = {};
      try {
        const rawO = localStorage.getItem(PARAM_TEMPLATE_OVERRIDES_STORAGE_KEY);
        if (rawO) overrides = JSON.parse(rawO) || {};
      } catch (_) {}
      const entSettings = collectEnterpriseSettings();
      let opsTable = [];
      try {
        if (entSettings.tool_database_text) {
          const parsed = JSON.parse(entSettings.tool_database_text);
          if (parsed && Array.isArray(parsed.ops_table)) opsTable = parsed.ops_table;
        }
      } catch (_) {}
      const ecoBundle = collectEcoBundleFromDom();
      overrides[activeId] = {
        enterprise: {
          ...entSettings,
          tool_database_text: JSON.stringify({ ops_table: opsTable }, null, 2)
        },
        economics: JSON.parse(JSON.stringify(ecoBundle))
      };
      localStorage.setItem(PARAM_TEMPLATE_OVERRIDES_STORAGE_KEY, JSON.stringify(overrides));
    } catch (_) {}
  }
  function saveCustomParamTemplates(customTemplates) {
    try {
      localStorage.setItem(PARAM_TEMPLATES_STORAGE_KEY, JSON.stringify(customTemplates || []));
    } catch (e) {
      console.warn("Не удалось сохранить пользовательские шаблоны:", e);
    }
  }
  function getActiveParamTemplateId() {
    return localStorage.getItem(ACTIVE_PARAM_TEMPLATE_STORAGE_KEY) || "default_verification";
  }
  function setActiveParamTemplateId(id) {
    localStorage.setItem(ACTIVE_PARAM_TEMPLATE_STORAGE_KEY, id);
  }
  function getActiveParamTemplate() {
    const activeId = getActiveParamTemplateId();
    const all = getAllParamTemplates();
    return all.find((t) => t.id === activeId) || all.find((t) => t.id === "default_verification") || BUILTIN_PARAM_TEMPLATES[0];
  }
  async function applyParamTemplate(templateId, notifyUser = true) {
    const all = getAllParamTemplates();
    const tpl = all.find((t) => t.id === templateId) || all.find((t) => t.id === "default_verification") || BUILTIN_PARAM_TEMPLATES[0];
    if (!tpl || !tpl.data) return;
    setActiveParamTemplateId(tpl.id);
    const ent = tpl.data.enterprise || {};
    fillEnterpriseSettings(ent);
    const opsBody = $("drawerEnterpriseOpsBody");
    if (opsBody) {
      try {
        let rows = [];
        const raw = (ent.tool_database_text || "").trim();
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && Array.isArray(parsed.ops_table)) rows = parsed.ops_table;
        }
        if (!rows.length) rows = [new Array(8).fill("")];
        opsBody.innerHTML = rows
          .map(
            (row, rIdx) =>
              `<tr data-row="${rIdx}">${[0, 1, 2, 3, 4, 5, 6, 7]
                .map((cIdx) => `<td><input class="enterprise-ops-input" data-col="${cIdx}" value="${escHtml(row[cIdx] ?? "")}" /></td>`)
                .join("")}</tr>`
          )
          .join("");
      } catch (_) {}
    }
    try {
      await saveEnterpriseSettingsSilent();
    } catch (err) {
      console.warn("Ошибка сохранения настроек предприятия в API при смене шаблона:", err);
    }
    const ecoData = tpl.data.economics || {};
    const t = ecoData.tables || {};
    ecoTableRowsState.norms = normalizeNormsBucket(t.norms);
    ecoTableRowsState.materials = normalizeMaterialsBucket(t.materials);
    ecoTableRowsState.labor = normalizeLaborBucket(t.labor);
    ecoTableRowsState.services = Array.isArray(t.services) ? t.services.map((x) => normalizeServiceRow(x)) : [];
    plannedCalcState = t.planned_calc ? { ...t.planned_calc } : defaultPlannedCalcState();
    try {
      setEcoRawStorageEntry(ecoData);
      void persistEconomicsWorkspaceToServer();
      syncEnterpriseSettingsFromEcoMaterials();
    } catch (err) {
      console.warn("Ошибка синхронизации экономики при смене шаблона:", err);
    }
    updateParamTemplateBadges(tpl.name);
    renderParamTemplatesList();
    if (notifyUser) {
      showToast(`Применён профиль: ${tpl.name}`, "success");
    }
  }
  function updateParamTemplateBadges(templateName) {
    const mainBadgeName = $("analyzeSetupActiveTemplateName");
    if (mainBadgeName) mainBadgeName.textContent = templateName;
    const modalBadge = $("paramTemplatesCurrentBadge");
    if (modalBadge) modalBadge.textContent = templateName;
  }
  function renderParamTemplatesList() {
    const listEl = $("paramTemplatesList");
    if (!listEl) return;
    const activeId = getActiveParamTemplateId();
    const all = getAllParamTemplates();
    listEl.innerHTML = all
      .map((t) => {
        const isActive = t.id === activeId;
        const tagText = t.tag || (t.isBuiltin ? "Системный" : "Пользовательский");
        return `
          <div class="param-template-item ${isActive ? "is-active" : ""}" data-template-id="${escHtml(t.id)}">
            <div class="param-template-item-content">
              <div class="param-template-item-header">
                <span class="param-template-item-name">${escHtml(t.name)}</span>
                <span class="param-template-item-tag">${escHtml(tagText)}</span>
              </div>
              <div class="param-template-item-desc">${escHtml(t.description || "Пользовательский профиль параметров предприятия и расчетов.")}</div>
            </div>
            <div>
              <button type="button" class="param-template-select-btn" data-template-select-id="${escHtml(t.id)}">
                ${isActive ? "✓ Выбран" : "Выбрать"}
              </button>
            </div>
          </div>
        `;
      })
      .join("");
    listEl.querySelectorAll(".param-template-item").forEach((item) => {
      item.addEventListener("click", (e) => {
        const id = item.getAttribute("data-template-id");
        if (id) {
          applyParamTemplate(id, true);
        }
      });
    });
  }
  function openParamTemplatesModal() {
    const modal = $("paramTemplatesModal");
    if (!modal) return;
    renderParamTemplatesList();
    const active = getActiveParamTemplate();
    updateParamTemplateBadges(active.name);
    modal.classList.remove("hidden");
    modal.setAttribute("aria-hidden", "false");
  }
  function closeParamTemplatesModal() {
    const modal = $("paramTemplatesModal");
    if (!modal) return;
    modal.classList.add("hidden");
    modal.setAttribute("aria-hidden", "true");
  }
  function openCreateParamTemplateModal() {
    closeParamTemplatesModal();
    const modal = $("createParamTemplateModal");
    if (!modal) return;
    const nameInput = $("createTemplateNameInput");
    if (nameInput) {
      nameInput.value = "";
      nameInput.focus();
    }
    modal.classList.remove("hidden");
    modal.setAttribute("aria-hidden", "false");
  }
  function closeCreateParamTemplateModal() {
    const modal = $("createParamTemplateModal");
    if (!modal) return;
    modal.classList.add("hidden");
    modal.setAttribute("aria-hidden", "true");
  }
  function wireParamTemplatesEventListeners() {
    const setupParamTemplateBtn = $("setupParamTemplateBtn");
    setupParamTemplateBtn?.addEventListener("click", () => {
      openParamTemplatesModal();
    });
    $("paramTemplatesModalClose")?.addEventListener("click", () => closeParamTemplatesModal());
    $("paramTemplatesModalDone")?.addEventListener("click", () => closeParamTemplatesModal());
    $("paramTemplatesModal")?.addEventListener("click", (e) => {
      if (e.target === $("paramTemplatesModal")) closeParamTemplatesModal();
    });
    $("btnOpenCreateTemplateModal")?.addEventListener("click", () => {
      openCreateParamTemplateModal();
    });
    $("createParamTemplateModalClose")?.addEventListener("click", () => {
      closeCreateParamTemplateModal();
      openParamTemplatesModal();
    });
    $("createParamTemplateCancel")?.addEventListener("click", () => {
      closeCreateParamTemplateModal();
      openParamTemplatesModal();
    });
    $("createParamTemplateModal")?.addEventListener("click", (e) => {
      if (e.target === $("createParamTemplateModal")) {
        closeCreateParamTemplateModal();
        openParamTemplatesModal();
      }
    });
    $("btnTplEditEnterprise")?.addEventListener("click", async () => {
      returnToCreateTemplateModal = true;
      closeCreateParamTemplateModal();
      try {
        await openAdminDrawer();
      } catch (err) {
        log("Параметры предприятия: " + (err.message || String(err)));
      }
    });
    $("btnTplEditEconomics")?.addEventListener("click", () => {
      returnToCreateTemplateModal = true;
      closeCreateParamTemplateModal();
      openEconomicsParamsModal();
    });
    $("btnSaveNewTemplate")?.addEventListener("click", async () => {
      const nameInput = $("createTemplateNameInput");
      const nameVal = (nameInput?.value || "").trim() || `Шаблон от ${new Date().toLocaleDateString("ru-RU")}`;
      const entSettings = collectEnterpriseSettings();
      let opsTable = [];
      try {
        if (entSettings.tool_database_text) {
          const parsed = JSON.parse(entSettings.tool_database_text);
          if (parsed && Array.isArray(parsed.ops_table)) opsTable = parsed.ops_table;
        }
      } catch (_) {}
      const ecoBundle = collectEcoBundleFromDom();
      const newTemplate = {
        id: "custom_tpl_" + Date.now(),
        name: nameVal,
        tag: "Пользовательский",
        description: "Пользовательский профиль технологических и стоимостных нормативов.",
        isBuiltin: false,
        createdAt: new Date().toISOString(),
        data: {
          enterprise: {
            ...entSettings,
            tool_database_text: JSON.stringify({ ops_table: opsTable }, null, 2)
          },
          economics: JSON.parse(JSON.stringify(ecoBundle))
        }
      };
      const all = getAllParamTemplates();
      const customOnly = all.filter((t) => !t.isBuiltin);
      customOnly.push(newTemplate);
      saveCustomParamTemplates(customOnly);
      await applyParamTemplate(newTemplate.id, false);
      closeCreateParamTemplateModal();
      openParamTemplatesModal();
      showToast(`Шаблон «${nameVal}» сохранён и активирован!`, "success");
    });
  }
  const origDrawerCloseBtn = $("drawerClose");
  if (origDrawerCloseBtn) {
    origDrawerCloseBtn.addEventListener("click", () => {
      if (returnToCreateTemplateModal) {
        returnToCreateTemplateModal = false;
        openCreateParamTemplateModal();
      }
    });
  }
  wireParamTemplatesEventListeners();
  setTimeout(() => { applyParamTemplate(getActiveParamTemplateId(), false); }, 50);
  setupEconomicsBtn?.addEventListener("click", () => {
    economicsReturnToAnalyzeSetup = true;
    openEconomicsParamsModal();
  });
  setupClarifyOpen?.addEventListener("click", () => {
    openAskAiModal({ returnToAnalyzeSetupOnCancel: true });
  });
  function updateTechProcessButtonText() {
    if (!setupTechProcessBtn) return;
    if (currentTechProcess === "auto") {
      setupTechProcessBtn.innerHTML = 'Выбор тех. процесса: <strong style="color: #10b981;">✨ Автоопределение (по чертежу)</strong>';
    } else if (currentTechProcess === "metal") {
      setupTechProcessBtn.innerHTML = 'Выбор тех. процесса: <strong style="color: #7f95ff;">Механическая обработка</strong>';
    } else if (currentTechProcess === "laser") {
      setupTechProcessBtn.innerHTML = 'Выбор тех. процесса: <strong style="color: #38bdf8;">Листовая обработка</strong>';
    } else if (currentTechProcess === "assembly_welding") {
      setupTechProcessBtn.innerHTML = 'Выбор тех. процесса: <strong style="color: #10b981;">Сварочно-сборочные работы</strong>';
    } else {
      setupTechProcessBtn.innerHTML = 'Выбор тех. процесса: <strong style="color: #10b981;">✨ Автоопределение (по чертежу)</strong>';
    }
  }
  function openTechProcessModal() {
    techProcessModal?.classList.remove("hidden");
    techProcessModal?.setAttribute("aria-hidden", "false");
    const btns = [
      { id: "techProcessAutoBtn", mode: "auto" },
      { id: "techProcessMetalBtn", mode: "metal" },
      { id: "techProcessAssemblyBtn", mode: "assembly_welding" },
      { id: "techProcessLaserBtn", mode: "laser" },
    ];
    for (const b of btns) {
      const el = $(b.id);
      if (!el) continue;
      if (currentTechProcess === b.mode) {
        el.style.border = "2px solid #10b981";
        el.style.background = "linear-gradient(135deg, rgba(16, 185, 129, 0.28) 0%, rgba(5, 150, 105, 0.38) 100%)";
        el.style.boxShadow = "0 0 12px rgba(16, 185, 129, 0.35)";
      } else {
        el.style.border = "1px solid var(--border, #334155)";
        el.style.background = "var(--surface-2, #1e293b)";
        el.style.boxShadow = "none";
      }
    }
  }
  function closeTechProcessModal() {
    techProcessModal?.classList.add("hidden");
    techProcessModal?.setAttribute("aria-hidden", "true");
  }
  setupTechProcessBtn?.addEventListener("click", () => {
    openTechProcessModal();
  });
  techProcessCancel?.addEventListener("click", () => {
    closeTechProcessModal();
  });
  techProcessModal?.addEventListener("click", (event) => {
    if (event.target === techProcessModal) closeTechProcessModal();
  });
  techProcessAutoBtn?.addEventListener("click", () => {
    currentTechProcess = "auto";
    setAssemblyMode(false, "auto");
    updateTechProcessButtonText();
    closeTechProcessModal();
  });
  techProcessAssemblyBtn?.addEventListener("click", () => {
    currentTechProcess = "assembly_welding";
    setAssemblyMode(true);
    updateTechProcessButtonText();
    closeTechProcessModal();
  });
  techProcessMetalBtn?.addEventListener("click", () => {
    currentTechProcess = "metal";
    setAssemblyMode(false);
    updateTechProcessButtonText();
    closeTechProcessModal();
  });
  techProcessLaserBtn?.addEventListener("click", () => {
    currentTechProcess = "laser";
    setAssemblyMode(false, "laser");
    updateTechProcessButtonText();
    closeTechProcessModal();
  });
  btnExportCabinetStats?.addEventListener("click", () => {
    if (!lastSessionPayload?.dashboard) return;
    const exportPayload = {
      exported_at: new Date().toISOString(),
      user: lastSessionPayload.user,
      quota: lastSessionPayload.quota,
      dashboard: lastSessionPayload.dashboard,
    };
    const blob = new Blob([JSON.stringify(exportPayload, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    const safeLogin = (lastSessionPayload.user && lastSessionPayload.user.login) || "user";
    a.href = URL.createObjectURL(blob);
    a.download = `umnyy-inzhener-stats-${String(safeLogin).replace(/[^\w\-]+/g, "_")}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  });
  window.addEventListener("storage", (event) => {
    if (event.key === tokenKey && !event.newValue) {
      history.replaceState({ spa: 1 }, "", ROUTES.auth);
      requireAuthScreen();
    }
  });
  window.addEventListener("focus", () => {
    if (!getToken()) {
      if (normalizePath() === ROUTES.workspace) history.replaceState({ spa: 1 }, "", ROUTES.auth);
      requireAuthScreen();
    }
  });
  saveSettingsBtn.addEventListener("click", saveEnterpriseSettings);
  materialCsvInput.addEventListener("change", () => importCsvToTextarea(materialCsvInput, enterpriseFields.material_prices_text, "цены материалов"));
  toolCsvInput.addEventListener("change", () => importCsvToTextarea(toolCsvInput, enterpriseFields.tool_database_text, "база инструмента"));
  drawerClose.addEventListener("click", closeDrawer);
  drawer.addEventListener("click", (event) => {
    if (event.target === drawer) closeDrawer();
  });
  drawerContent.addEventListener("click", async (event) => {
    const delBtn = event.target.closest("[data-del-user]");
    if (delBtn && drawerContent.contains(delBtn) && drawerTitle.textContent === "Учётные записи") {
      event.preventDefault();
      event.stopPropagation();
      const id = Number(delBtn.dataset.delUser);
      if (!id || !confirm(`Отключить учётную запись #${id}? Пользователь не сможет войти.`)) return;
      try {
        await api(`/api/admin/users/${id}`, { method: "DELETE", headers: authHeaders() });
        log(`Учётная запись ${id} отключена`);
        await openUsersAdminDrawer();
      } catch (e) {
        log("Админ: " + e.message);
      }
      return;
    }
    const row = event.target.closest("tr[data-id]");
    if (!row || !drawerContent.contains(row)) return;
    if (!drawerTitle.textContent.includes("История")) return;
    try {
      row.classList.add("loading");
      const data = await api(`/api/history/${row.dataset.id}`, { headers: authHeaders() });
      await restoreHistoryRecord(data.record);
    } catch (e) {
      log("История: " + e.message);
      statusEl.textContent = "Не удалось открыть запись истории";
      statusEl.style.color = "var(--error)";
    } finally {
      row.classList.remove("loading");
    }
  });
  document.querySelectorAll(".drawer-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.drawer === "history") openHistoryDrawer();
      if (btn.dataset.drawer === "nuances") openNuancesDrawer();
      if (btn.dataset.drawer === "users") openUsersAdminDrawer();
    });
  });
  function bindPreviewWheelOnCard(cardEl, imgEl) {
    if (!cardEl || !imgEl) return;
    cardEl.addEventListener(
      "wheel",
      (e) => {
        if (e.target.closest("button")) return;
        if (!imgEl || imgEl.classList.contains("hidden")) return;
        e.preventDefault();
        e.stopPropagation();
        setPreviewScale(previewScale * (e.deltaY < 0 ? 1.1 : 0.9));
      },
      { passive: false, capture: true }
    );
  }
  workspaceMainIdle?.addEventListener(
    "wheel",
    (e) => {
      if (workspaceMainIdle.classList.contains("hidden")) return;
      if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
      }
    },
    { passive: false, capture: true }
  );
  bindPreviewWheelOnCard(previewWrap?.closest(".workspace-preview-card"), previewImg);
  bindPreviewWheelOnCard(setupPreviewWrap?.closest(".analyze-setup-preview-card"), setupPreviewImg);
  bindPreviewPointerPan(previewWrap);
  bindPreviewPointerPan(setupPreviewWrap);
  previewImg?.addEventListener("load", () => {
    setPreviewScale(previewScale);
    syncPreviewPanCursor();
  });
  setupPreviewImg?.addEventListener("load", () => {
    setPreviewScale(previewScale);
    syncPreviewPanCursor();
  });
  if (typeof ResizeObserver !== "undefined") {
    const ro = new ResizeObserver(() => syncPreviewPanCursor());
    if (previewWrap) ro.observe(previewWrap);
    if (setupPreviewWrap) ro.observe(setupPreviewWrap);
  }
  window.addEventListener("resize", () => syncPreviewPanCursor());
  function wirePreviewZoomPair(zoomInEl, zoomOutEl, resetEl) {
    zoomInEl?.addEventListener("click", () => setPreviewScale(previewScale * 1.15));
    zoomOutEl?.addEventListener("click", () => setPreviewScale(previewScale / 1.15));
    resetEl?.addEventListener("click", () => {
      setPreviewScale(1);
      if (previewWrap) { previewWrap.scrollLeft = 0; previewWrap.scrollTop = 0; }
      if (setupPreviewWrap) { setupPreviewWrap.scrollLeft = 0; setupPreviewWrap.scrollTop = 0; }
    });
  }
  wirePreviewZoomPair($("previewZoomIn"), $("previewZoomOut"), $("previewZoomReset"));
  wirePreviewZoomPair($("setupPreviewZoomIn"), $("setupPreviewZoomOut"), $("setupPreviewZoomReset"));
  fileInput.addEventListener("change", async () => {
    try {
      currentTechProcess = "auto";
      setAssemblyMode(false, "auto");
      updateTechProcessButtonText();
      const f = fileInput.files?.[0];
      syncAnalyzeButton(false);
      syncAnalyzeSetupStatus();
      if (!f) {
        hideDrawingPreviews();
        syncWorkspaceStatusAfterFilesChanged();
        return;
      }
      statusEl.textContent = `Чертёж: ${f.name} — можно запускать анализ (при желании добавьте DWG в параметрах ниже).`;
      clearOutputs();
      cadReportText = "";
      cadContextPayload = "";
      cadBridgeReportReady = false;
      renderCadReportPanel();
      currentProjectClarifications = [];
      saveProjectClarifications();
      if (plannedCalcState) {
        if (String(plannedCalcState.product_name || "").includes("БПАГ") || String(plannedCalcState.tech_docs || "").includes("БПАГ")) {
          plannedCalcState.product_name = "";
          plannedCalcState.tech_docs = "";
          plannedCalcState.totals = {};
          applyPlannedCalcInputsToDom();
        }
      }
      if (ecoTableRowsState?.materials?.form4?.section1) {
        ecoTableRowsState.materials.form4.section1 = ecoTableRowsState.materials.form4.section1.filter(
          (m) =>
            !String(m?.name || "").includes("БПАГ") &&
            !String(m?.name || "").includes("ХВГ") &&
            String(m?.price || "").trim() !== "628"
        );
      }
      loadProjectClarifications();
      const ext = fileExt(f.name);
      const needsServerPreview = ext === "pdf" || ext === "tif" || ext === "tiff";
      if (needsServerPreview) {
        statusEl.textContent = `Чертёж: ${f.name} — готовим превью...`;
        await loadPreviewFromServer(f);
        statusEl.textContent = `Чертёж: ${f.name} — превью готово, можно запускать анализ.`;
        return;
      }
      const url = URL.createObjectURL(f);
      previewImg.onerror = () => {
        URL.revokeObjectURL(url);
        previewImg.onerror = null;
        void loadPreviewFromServer(f).catch((err) => log("Превью: " + (err.message || String(err))));
      };
      previewImg.onload = () => {
        previewImg.onerror = null;
        if (setupPreviewImg) {
          setupPreviewImg.src = previewImg.src;
          setupPreviewImg.draggable = false;
          setupPreviewImg.classList.remove("hidden");
        }
        setupPreviewPlaceholder?.classList.add("hidden");
        setPreviewScale(1);
        URL.revokeObjectURL(url);
        requestAnimationFrame(() => syncPreviewPanCursor());
      };
      previewImg.draggable = false;
      previewImg.src = url;
      if (setupPreviewImg) {
        setupPreviewImg.src = url;
        setupPreviewImg.draggable = false;
      }
      previewImg.classList.remove("hidden");
      if (setupPreviewImg) setupPreviewImg.classList.add("hidden");
      previewPlaceholder?.classList.add("hidden");
      if (setupPreviewPlaceholder) {
        setupPreviewPlaceholder.textContent = "Загрузка превью...";
        setupPreviewPlaceholder.classList.remove("hidden");
      }
    } finally {
      blurSetupFilePickButtons();
    }
  });
  cadInput?.addEventListener("change", () => {
    syncAnalyzeButton(false);
    syncAnalyzeSetupStatus();
    blurSetupFilePickButtons();
    const cad = cadInput.files?.[0];
    loadProjectClarifications();
    if (cad) {
      cadBridgeReportReady = false;
      statusEl.textContent = `CAD-файл: ${cad.name} — нажмите анализ.`;
      log("CAD: " + cad.name);
    } else {
      syncWorkspaceStatusAfterFilesChanged();
    }
  });
  function syncAssemblyFileLabels() {
    if (assemblyPartsFileNames) {
      const files = assemblyPartsInput?.files;
      if (files && files.length > 0) {
        assemblyPartsFileNames.textContent = Array.from(files).map(f => f.name).join(", ");
      } else {
        assemblyPartsFileNames.textContent = "Не выбраны";
      }
    }
    if (assemblySpecFileName) {
      const file = assemblySpecInput?.files?.[0];
      if (file) {
        assemblySpecFileName.textContent = file.name;
      } else {
        assemblySpecFileName.textContent = "Не выбрана";
      }
    }
  }
  function updateModeButtonsStyle() {
    if (!btnModePart || !btnModeAssembly) return;
    if (isAssemblyModeActive) {
      btnModeAssembly.classList.add("active");
      btnModeAssembly.setAttribute("aria-selected", "true");
      btnModeAssembly.style.background = "linear-gradient(135deg, #10b981 0%, #059669 100%)";
      btnModeAssembly.style.color = "#ffffff";
      btnModeAssembly.style.border = "1px solid rgba(52, 211, 153, 0.7)";
      btnModeAssembly.style.boxShadow = "0 2px 10px rgba(16, 185, 129, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.3)";
      btnModeAssembly.style.fontWeight = "700";
      btnModePart.classList.remove("active");
      btnModePart.setAttribute("aria-selected", "false");
      btnModePart.style.background = "transparent";
      btnModePart.style.color = "rgba(247, 248, 251, 0.68)";
      btnModePart.style.border = "1px solid transparent";
      btnModePart.style.boxShadow = "none";
      btnModePart.style.fontWeight = "600";
    } else {
      btnModePart.classList.add("active");
      btnModePart.setAttribute("aria-selected", "true");
      btnModePart.style.background = "linear-gradient(135deg, #10b981 0%, #059669 100%)";
      btnModePart.style.color = "#ffffff";
      btnModePart.style.border = "1px solid rgba(52, 211, 153, 0.7)";
      btnModePart.style.boxShadow = "0 2px 10px rgba(16, 185, 129, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.3)";
      btnModePart.style.fontWeight = "700";
      btnModeAssembly.classList.remove("active");
      btnModeAssembly.setAttribute("aria-selected", "false");
      btnModeAssembly.style.background = "transparent";
      btnModeAssembly.style.color = "rgba(247, 248, 251, 0.68)";
      btnModeAssembly.style.border = "1px solid transparent";
      btnModeAssembly.style.boxShadow = "none";
      btnModeAssembly.style.fontWeight = "600";
    }
  }
  function setAssemblyMode(active, forcedTechProcess = null) {
    isAssemblyModeActive = !!active;
    updateModeButtonsStyle();
    if (isAssemblyModeActive) {
      analyzeSetupPrimary?.classList.add("hidden");
      analyzeSetupAssembly?.classList.remove("hidden");
      currentTechProcess = "assembly_welding";
      log("Выбран режим «Сборочный чертеж» (СБ + сварка/сборка).");
    } else {
      analyzeSetupAssembly?.classList.add("hidden");
      analyzeSetupPrimary?.classList.remove("hidden");
      if (forcedTechProcess) {
        currentTechProcess = forcedTechProcess;
      } else if (currentTechProcess !== "laser" && currentTechProcess !== "auto") {
        currentTechProcess = "auto";
      }
      if (currentTechProcess === "laser") {
        log("Выбран режим «Деталь» (лазерная / плазменная резка).");
      } else {
        log("Выбран режим «Деталь» (механическая обработка).");
      }
    }
    updateTechProcessButtonText();
    syncAnalyzeButton(false);
    updateRequiredCounter();
  }
  btnModePart?.addEventListener("click", () => setAssemblyMode(false));
  btnModeAssembly?.addEventListener("click", () => setAssemblyMode(true));
  toggleAssemblyModeBtn?.addEventListener("click", () => setAssemblyMode(!isAssemblyModeActive));
  updateModeButtonsStyle();
  setupAssemblyMainBtn?.addEventListener("click", () => {
    if (requiredFilesLocked) return;
    fileInput.click();
  });
  setupAssemblyPartsBtn?.addEventListener("click", () => {
    if (requiredFilesLocked) return;
    assemblyPartsInput?.click();
  });
  setupAssemblySpecBtn?.addEventListener("click", () => {
    if (requiredFilesLocked) return;
    assemblySpecInput?.click();
  });
  assemblyPartsInput?.addEventListener("change", () => {
    syncAnalyzeButton(false);
    syncAssemblyFileLabels();
    blurSetupFilePickButtons();
    const files = assemblyPartsInput.files;
    if (files && files.length > 0) {
      statusEl.textContent = `Прикреплено деталей: ${files.length}.`;
    }
  });
  assemblySpecInput?.addEventListener("change", () => {
    syncAnalyzeButton(false);
    syncAssemblyFileLabels();
    blurSetupFilePickButtons();
    const file = assemblySpecInput.files?.[0];
    if (file) {
      statusEl.textContent = `Спецификация: ${file.name}.`;
    }
  });
  workspaceTabSelect?.addEventListener("change", () => {
    activateTab(workspaceTabSelect.value);
  });
  btnAnalyze.addEventListener("click", async () => {
    const f = fileInput.files?.[0];
    const cad = cadInput?.files?.[0];
    const hasCadBridgeData = cadBridgeReportReady && !!(cadReportText || "").trim();
    if (!f && !cad && !hasCadBridgeData) {
      statusEl.textContent = "Добавьте изображение чертежа и/или CAD-файл (DWG…).";
      statusEl.style.color = "var(--accent)";
      return;
    }
    const hasCad = !!cad || hasCadBridgeData;
    const hasMain = !!f;
    initWorkspaceAnalysisSteps(hasCad, hasMain);
    setWorkspaceMainAnalysisVisible(true);
    setBusy(true);
    statusEl.textContent = "Выполняется анализ…";
    statusEl.style.color = "var(--text)";
    bumpWorkspaceProgress();
    showAnalysisLoadingScreen(
      true,
      document.getElementById("analysisLoadingTitle")?.dataset.defaultTitle || "Выполняется инженерный анализ чертежа",
      "ИИ распознаёт геометрию, размеры, шероховатости и рассчитывает нормы времени…",
      "Обработка нейросетью"
    );
    let analysisPanelOutcome = "idle";
    try {
      if (cad) {
        cadReportText = "⏳ Выполняется CAD-анализ...";
        renderCadReportPanel();
        const cadFd = new FormData();
        cadFd.append("cad_file", cad);
        try {
          const cadData = await api("/api/analyze-cad", { method: "POST", body: cadFd, headers: authHeaders() });
          cadReportText =
            cadData.textual_description || cadData.report_text || "CAD-отчет пуст.";
          cadContextPayload = buildFullCadContextPayload(cadData);
          renderCadReportPanel();
          if (lastData) {
            const prev = (lastBaseResultPlain || lastData.result_plain || lastData.final_clean || "").trim();
            if (prev) renderFormattedResult(composeResultPlain(prev));
          }
          log("CAD-анализ завершен.");
        } catch (e) {
          cadReportText = `Ошибка CAD-анализа:\n${e.message || String(e)}`;
          cadContextPayload = "";
          renderCadReportPanel();
          log("CAD: " + String(e));
        }
        bumpWorkspaceProgress();
      } else if (hasCadBridgeData) {
        log("CAD: используем ранее полученный отчёт из файла-переносчика.");
        bumpWorkspaceProgress();
      }
      if (f) {
        const fd = new FormData();
        fd.append("file", f);
        fd.append("enterprise_settings", JSON.stringify(collectEnterpriseSettings()));
        fd.append("user_clarifications", JSON.stringify(currentProjectClarifications));
        fd.append("tech_process", currentTechProcess);
        fd.append("from_ui", "true");
        if (isAssemblyModeActive) {
          fd.append("is_assembly_mode", "true");
          if (assemblyPartsInput?.files) {
            for (let i = 0; i < assemblyPartsInput.files.length; i++) {
              fd.append("assembly_parts", assemblyPartsInput.files[i]);
            }
          }
          if (assemblySpecInput?.files?.[0]) {
            fd.append("assembly_spec", assemblySpecInput.files[0]);
          }
        }
        try {
          fd.append("economics_params", JSON.stringify(collectEcoBundleFromDom()));
        } catch (e) {
          log("Экономика: не удалось сериализовать параметры для анализа: " + String(e));
        }
        const cadCtx = String(cadContextPayload || cadReportText || "").trim();
        if (cadCtx && !String(cadReportText || "").startsWith("Ошибка CAD-анализа")) {
          fd.append(
            "cad_context",
            cadCtx.length > CAD_CONTEXT_CLIENT_MAX_CHARS ? cadCtx.slice(0, CAD_CONTEXT_CLIENT_MAX_CHARS) : cadCtx
          );
        }
        const erpSnap = collectErpSnapshotForAnalyze();
        if (erpSnap) fd.append("erp_context", erpSnap);
        const data = await api("/api/analyze", { method: "POST", body: fd, headers: authHeaders() });
        if (data.needs_clarification && data.session_id) {
          outResult.textContent = "";
          if (outCad) outCad.textContent = "";
          outTech.textContent = "";
          outOtk.textContent = "";
          outGlossary.textContent = "";
          outEconomics.textContent = ""; $("pureCostBanner")?.classList.add("hidden");
          lastData = null;
          activeRecord = null;
          if (data.preview_png_base64) {
            showDrawingPreviewFromSrc("data:image/png;base64," + data.preview_png_base64);
          }
          renderClarifications([]);
          const apiLine = data.api_usage?.summary_ru;
          if (apiLine) log("Расход API (предварительный этап): " + apiLine);
          if (data.tech_card_attached) log("Технологическая карта: использовано символов текста " + (data.tech_card_chars ?? "?"));
          log(
            "Перед итоговым отчётом нужны ответы на " + (data.clarification_questions || []).length + " вопрос(ов). См. окно."
          );
          renderQuota(data.quota);
          statusEl.textContent = "Ответьте на вопросы в окне — затем будет сформирован полный отчёт.";
          statusEl.style.color = "var(--accent)";
          showAnalysisLoadingScreen(false);
          openClarifyModal(data);
          analysisPanelOutcome = "waiting_clarification";
          return;
        }
        bumpWorkspaceProgress();
        applyAnalyzeResult(data);
        bumpWorkspaceProgress();
        showAnalysisLoadingScreen(false);
        if (!statusEl.textContent.includes("Ответьте на вопросы")) {
          statusEl.textContent = "✅ Анализ завершен";
          statusEl.style.color = "var(--success)";
        }
        analysisPanelOutcome = "success";
      } else if ((cad || hasCadBridgeData) && !hasMain) {
        bumpWorkspaceProgress();
        const cadErr = cadReportText.includes("Ошибка CAD-анализа");
        statusEl.textContent = cadErr ? "CAD завершился с ошибкой — см. вкладку «Логи»." : "✅ CAD-анализ завершён";
        statusEl.style.color = cadErr ? "var(--error)" : "var(--success)";
        analysisPanelOutcome = cadErr ? "idle" : "success";
        if (!cadErr) {
          renderFormattedResult(
            "Отчёт ИИ по изображению чертежа не запускался — без файла чертежа доступен только CAD-анализ. Откройте вкладку «CAD-анализ»."
          );
          activateTab("cad");
        }
      }
    } catch (e) {
      const errMsg = e.message || String(e) || "Ошибка сети или сервера";
      log(errMsg);
      setWorkspaceMainAnalysisVisible(true);
      statusEl.textContent = `⚠️ Ошибка анализа: ${errMsg}`;
      statusEl.style.color = "var(--error)";
      analysisPanelOutcome = "error";
      if (flowStepsEl) {
        flowStepsEl.innerHTML = `
          <div class="flow-pill flow-pill--error" style="border-color: #ef4444; background: rgba(239, 68, 68, 0.15); color: #fca5a5; width: 100%; box-sizing: border-box;">
            <strong style="color: #ef4444;">⚠️ Ошибка при анализе чертежа</strong><br />
            <span>${escHtml(errMsg)}</span>
          </div>
        `;
      }
      if (flowFill) {
        flowFill.style.width = "100%";
      }
      if (flowPercent) {
        flowPercent.textContent = "Ошибка";
      }
      if (!lastData) {
        outResult.innerHTML = `
          <div class="result-error-banner" style="padding: 24px; border: 1px solid rgba(239, 68, 68, 0.4); border-radius: 12px; background: rgba(239, 68, 68, 0.08); margin: 16px 0;">
            <h3 style="color: #ef4444; margin-top: 0; display: flex; align-items: center; gap: 8px; font-size: 16px;">
              <span>⚠️</span> <span>Не удалось выполнить анализ чертежа</span>
            </h3>
            <p style="color: rgba(255, 255, 255, 0.9); font-size: 14px; line-height: 1.5; margin: 8px 0 16px 0;">
              ${escHtml(errMsg)}
            </p>
            <div style="font-size: 13px; color: rgba(255, 255, 255, 0.6); margin-bottom: 16px;">
              Возможные причины: бэкенд ИИ (порт 8010) недоступен, неверно указаны параметры API в файле .env, либо превышено время ожидания ответа модели.
            </div>
            <button type="button" class="btn btn--primary" id="btnRetryAnalyzeFromError" style="padding: 8px 18px; font-weight: 600; cursor: pointer;">
              🔄 Повторить запуск анализа
            </button>
          </div>
        `;
        const retryBtn = $("btnRetryAnalyzeFromError");
        if (retryBtn) retryBtn.addEventListener("click", () => btnAnalyze.click());
      }
      const quota = await api("/api/quota", { headers: authHeaders() }).catch(() => null);
      if (quota) renderQuota(quota);
    } finally {
      showAnalysisLoadingScreen(false);
      setBusy(false, analysisPanelOutcome);
    }
  });
  clarifyModalCancel?.addEventListener("click", () => {
    showAnalysisLoadingScreen(false);
    closeClarifyModal();
    statusEl.textContent = "Уточнения отменены. При необходимости запустите анализ снова.";
    statusEl.style.color = "var(--muted)";
    setBusy(false, "idle");
    setWorkspaceMainAnalysisVisible(false);
  });
  clarifyModalSubmit?.addEventListener("click", async () => {
    const sid = clarifyModal?.dataset.sessionId;
    if (!sid || !clarifyModalFields) return;
    const areas = [...clarifyModalFields.querySelectorAll("textarea[data-index]")].sort(
      (a, b) => parseInt(a.getAttribute("data-index"), 10) - parseInt(b.getAttribute("data-index"), 10)
    );
    const answers = areas.map((el) => (el.value || "").trim());
    const batchInput = $("clarifyBatchSizeInput");
    let batchSize = 1;
    if (batchInput) {
      const parsed = parseInt(batchInput.value, 10);
      if (!isNaN(parsed) && parsed > 0) {
        batchSize = parsed;
      }
    }
    const seriesInput = $("clarifySeriesSizeInput");
    let seriesSize = 100;
    if (seriesInput) {
      const parsedSeries = parseInt(seriesInput.value, 10);
      if (!isNaN(parsedSeries) && parsedSeries > 0) {
        seriesSize = parsedSeries;
      }
    }
    const selectedTech = clarifyModal.dataset.selectedTechProcess || currentTechProcess || "auto";
    const origBtnText = clarifyModalSubmit.textContent;
    clarifyModalSubmit.disabled = true;
    clarifyModalSubmit.textContent = "⌛ Формируем итоговый отчёт...";
    if (clarifyModalCancel) clarifyModalCancel.disabled = true;
    const errEl = $("clarifyModalError");
    if (errEl) { errEl.textContent = ""; errEl.classList.add("hidden"); }
    initCompleteAnalysisSteps();
    setBusy(true);
    showAnalysisLoadingScreen(
      true,
      "Формирование итогового отчёта и сметы",
      "ИИ применяет подтверждённые параметры партии и серийности, нормирует время и рассчитывает смету…",
      "Финальный расчет"
    );
    statusEl.textContent = "Формируем итоговый отчёт...";
    statusEl.style.color = "var(--text)";
    let analysisPanelOutcome = "idle";
    try {
      const data = await api("/api/analyze/complete", {
        method: "POST",
        headers: authHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          session_id: sid,
          answers,
          batch_size: batchSize,
          series_size: seriesSize,
          tech_process: selectedTech,
        }),
      });
      currentTechProcess = "auto";
      setAssemblyMode(false, "auto");
      updateTechProcessButtonText();
      bumpWorkspaceProgress();
      applyAnalyzeResult(data);
      bumpWorkspaceProgress();
      statusEl.textContent = "✅ Анализ завершен";
      statusEl.style.color = "var(--success)";
      analysisPanelOutcome = "success";
      closeClarifyModal();
      showAnalysisLoadingScreen(false);
    } catch (e) {
      log(String(e));
      setWorkspaceMainAnalysisVisible(true);
      const errMsg = e.message || "Ошибка завершения анализа";
      statusEl.textContent = errMsg;
      statusEl.style.color = "var(--error)";
      analysisPanelOutcome = "error";
      if (flowStepsEl) {
        flowStepsEl.innerHTML = `
          <div class="flow-pill flow-pill--error" style="border-color: #ef4444; background: rgba(239, 68, 68, 0.15); color: #fca5a5; width: 100%; box-sizing: border-box;">
            <strong style="color: #ef4444;">⚠️ Ошибка формирования отчёта</strong><br />
            <span>${escHtml(errMsg)}</span>
          </div>
        `;
      }
      if (flowFill) {
        flowFill.style.width = "100%";
      }
      if (flowPercent) {
        flowPercent.textContent = "Ошибка";
      }
      if (errEl) {
        errEl.textContent = "Ошибка: " + errMsg;
        errEl.classList.remove("hidden");
      }
      clarifyModalSubmit.disabled = false;
      clarifyModalSubmit.textContent = "Повторить формирование отчёта";
      if (clarifyModalCancel) clarifyModalCancel.disabled = false;
      const quota = await api("/api/quota", { headers: authHeaders() }).catch(() => null);
      if (quota) renderQuota(quota);
    } finally {
      showAnalysisLoadingScreen(false);
      setBusy(false, analysisPanelOutcome);
      if (analysisPanelOutcome === "success") {
        clarifyModalSubmit.disabled = false;
        clarifyModalSubmit.textContent = origBtnText;
        if (clarifyModalCancel) clarifyModalCancel.disabled = false;
      }
    }
  });
  async function downloadPost(url, json, filenameFallback) {
    const res = await fetch(url, {
      method: "POST",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify(json),
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.detail || res.statusText);
    }
    const blob = await res.blob();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filenameFallback;
    a.click();
    URL.revokeObjectURL(a.href);
  }
  btnCopy.addEventListener("click", async () => {
    const text =
      composeResultPlain(lastBaseResultPlain || lastData?.result_plain || "") ||
      outResult.textContent ||
      "";
    if (!text.trim()) return log("Нечего копировать");
    await navigator.clipboard.writeText(text);
    log("Текст скопирован в буфер");
  });
  btnWord.addEventListener("click", async () => {
    const content = getCanonicalReportText();
    if (!content) return log("Сначала выполните анализ");
    try {
      await downloadPost("/api/export/word", { title: "ТЕХНИЧЕСКИЙ ОТЧЕТ ПО ЧЕРТЕЖУ", content, image_base64: previewImg.src }, "report.docx");
      log("Word сохранен");
    } catch (e) {
      log("Word: " + e.message);
    }
  });
  btnExcel.addEventListener("click", async () => {
    const content = getCanonicalReportText();
    if (!content.trim()) return log("Сначала выполните анализ");
    try {
      await downloadPost("/api/export/excel", { content }, "calculation.xlsx");
      log("Excel сохранен");
    } catch (e) {
      log("Excel: " + e.message);
    }
  });
  btnTdTk.addEventListener("click", async () => {
    const content = (outTech.textContent || "").trim();
    if (content.length < 10) return log("Нет данных технологии — сначала анализ");
    try {
      await downloadPost("/api/export/word", { title: "ТЕХНОЛОГИЧЕСКАЯ КАРТА (ТК)", content, image_base64: previewImg.src }, "tech_card.docx");
      log("ТК сохранена");
    } catch (e) {
      log("ТК: " + e.message);
    }
  });
  btnTcp.addEventListener("click", async () => {
    const content = getCanonicalReportText();
    if (!content) return log("Сначала выполните анализ чертежа");
    const snap = getEconomicsSnapshot();
    try {
      await downloadPost(
        "/api/export/tcp",
        {
          content,
          commercial_rows: snap?.commercial_rows || null,
          image_base64: previewImg.classList.contains("hidden") ? null : previewImg.src,
          drawing_filename: lastData?.filename || "",
          recipient_name: "",
          outgoing_number: "",
          outgoing_date: "",
        },
        "tkp.docx"
      );
      log("ТКП сохранено (tkp.docx)");
    } catch (e) {
      log("ТКП: " + e.message);
    }
  });
  btnNorm.addEventListener("click", async () => {
    const content = getCanonicalReportText();
    if (!content.trim()) return log("Сначала выполните анализ");
    try {
      await downloadPost("/api/export/norms", { content, enterprise_settings: lastData?.enterprise_settings || collectEnterpriseSettings() }, "norming.xlsx");
      log("Нормы сохранены");
    } catch (e) {
      log("Нормы: " + e.message);
    }
  });
  btnSupport?.addEventListener("click", () => {
    window.open("/static/support.html", "_blank", "noopener,noreferrer");
  });
  btnRebuild?.addEventListener("click", async () => {
    setRequiredFilesLocked(false);
    setWorkspaceMainAnalysisVisible(false);
    openAnalyzeSetupModal({ lockRequired: false });
    showApp(true);
    statusEl.textContent = "Пересборка: при необходимости смените файлы и нажмите «Начать анализ».";
    statusEl.style.color = "var(--accent)";
    syncAnalyzeButton(false);
    try {
      const me = await api("/api/me", { headers: authHeaders() });
      lastSessionPayload = me;
      renderDashboard(me);
      renderQuota(me.quota);
    } catch (_) {
    }
  });
  function startNewCalculation() {
    setRequiredFilesLocked(false);
    if (fileInput) fileInput.value = "";
    if (cadInput) cadInput.value = "";
    if (assemblyPartsInput) assemblyPartsInput.value = "";
    if (assemblySpecInput) assemblySpecInput.value = "";
    syncAssemblyFileLabels();
    clearOutputs();
    cadReportText = "";
    cadContextPayload = "";
    cadBridgeReportReady = false;
    renderCadReportPanel();
    currentProjectClarifications = [];
    saveProjectClarifications();
    if (plannedCalcState) {
      plannedCalcState.product_name = "";
      plannedCalcState.tech_docs = "";
      plannedCalcState.totals = {};
      applyPlannedCalcInputsToDom();
    }
    if (ecoTableRowsState?.materials?.form4?.section1) {
      ecoTableRowsState.materials.form4.section1 = ecoTableRowsState.materials.form4.section1.filter(
        (m) =>
          !String(m?.name || "").includes("ХВГ") &&
          !String(m?.name || "").includes("БПАГ") &&
          String(m?.price || "").trim() !== "628"
      );
    }
    workspaceAnalysisStepDefs = [];
    workspaceStepsCompleted = 0;
    syncAnalysisPanelAppearance("idle");
    setWorkspaceMainAnalysisVisible(false);
    openAnalyzeSetupModal({ lockRequired: false });
    showApp(true);
    syncAnalyzeSetupStatus();
    syncAnalyzeSetupDeferredReveal();
    syncAnalyzeButton(false);
    updateRequiredCounter();
    syncSetupPreviewFromWorkspace();
    statusEl.textContent = "Готово к новому расчёту: прикрепите файл чертежа.";
    statusEl.style.color = "var(--accent)";
    log("Начат новый расчёт. Прикрепите файл чертежа.");
  }
  btnNewCalculation?.addEventListener("click", startNewCalculation);
  btnToggleExpandResults?.addEventListener("click", () => {
    const contentRow = document.querySelector(".workspace-content-row.workspace-content-row--ds");
    if (!contentRow) return;
    const isExpanded = contentRow.classList.toggle("workspace-content-row--results-expanded");
    btnToggleExpandResults.textContent = isExpanded ? "🗗 Свернуть в сплит" : "⛶ Во весь экран";
    btnToggleExpandResults.title = isExpanded ? "Вернуть двухколоночный вид с предпросмотром чертежа" : "Развернуть результаты анализа во весь экран";
  });
  btnParamsAnalysis?.addEventListener("click", () => {
    setRequiredFilesLocked(true);
    openAnalyzeSetupModal({ lockRequired: true });
    statusEl.textContent = "Режим «Параметры анализа»: файл чертежа зафиксирован до пересборки.";
    statusEl.style.color = "var(--accent)";
  });
  btnAskAi?.addEventListener("click", () => {
    openAskAiModal({ returnToAnalyzeSetupOnCancel: false });
  });
  askAiCancel?.addEventListener("click", closeAskAiModal);
  askAiAddParam?.addEventListener("click", () => {
    const input = $("askAiInput");
    const value = (input?.value || "").trim();
    if (!value) return;
    loadProjectClarifications();
    currentProjectClarifications.push(value);
    saveProjectClarifications();
    openAskAiModal();
  });
  askAiSubmit?.addEventListener("click", () => {
    const input = $("askAiInput");
    const value = (input?.value || "").trim();
    if (value) {
      loadProjectClarifications();
      currentProjectClarifications.push(value);
      saveProjectClarifications();
      log("Добавлено уточнение для пересборки ответа");
    }
    askAiReturnToAnalyzeSetup = false;
    closeAskAiModal();
    if (canRunWorkspaceAnalysis()) {
      btnAnalyze.click();
    } else {
      statusEl.textContent = "Добавьте изображение чертежа или CAD и запустите анализ для пересборки ответа.";
      statusEl.style.color = "var(--accent)";
    }
  });
  enterpriseParamsCancel?.addEventListener("click", closeEnterpriseParamsModal);
  // Защита от случайного закрытия при клике на затемненную область (backdrop)
  enterpriseParamsModal?.addEventListener("click", (event) => {
    if (event.target === enterpriseParamsModal) {
      // Игнорируем клик вне контента модального окна во избежание потери введенных данных
      return;
    }
  });
  enterpriseParamsSave?.addEventListener("click", async () => {
    const dupes = checkEnterpriseMaterialDuplicates();
    if (dupes.length > 0) {
      if (typeof showToast === "function") {
        showToast(`Внимание: повторяющиеся наименования материалов (${dupes.join(", ")}). Исправьте или объедините строки перед сохранением.`, "warning");
      } else {
        alert(`Внимание: обнаружены дублирующиеся материалы: ${dupes.join(", ")}`);
      }
      return;
    }

    flushEnterpriseMaterialTableToTextarea();
    enterpriseParamsFields?.querySelectorAll("[data-enterprise-key]").forEach((node) => {
      const key = node.getAttribute("data-enterprise-key");
      if (!key || !enterpriseFields[key]) return;
      enterpriseFields[key].value = node.value || "";
    });
    const rows = parseMaterialPricesTextToRows(enterpriseFields.material_prices_text?.value);
    const firstRowWithPrice = rows.find((r) => r[4] && parseFloat(r[4].replace(",", ".")) > 0);
    if (firstRowWithPrice) {
      const p = firstRowWithPrice[4].trim();
      const curDef = (enterpriseFields.default_material_price_per_kg?.value || "").trim();
      if (!curDef || curDef === "628") {
        if (enterpriseFields.default_material_price_per_kg) {
          enterpriseFields.default_material_price_per_kg.value = p;
        }
      }
    }
    if (ecoTableRowsState?.materials?.form4?.section1) {
      ecoTableRowsState.materials.form4.section1 = ecoTableRowsState.materials.form4.section1.filter(
        (m) =>
          !String(m?.name || "").includes("ХВГ") &&
          !String(m?.name || "").includes("БПАГ") &&
          String(m?.price || "").trim() !== "628"
      );
      if (rows.length > 0 && rows.some((r) => r[1] && r[4])) {
        const userRows = rows
          .filter((r) => r[1] && r[4])
          .map((r) => ({
            name: r[1],
            unit: r[2] || "кг",
            consumption: r[3] || "1",
            price: r[4],
            vat: "без НДС",
            docs: "",
            supplier: "",
          }));
        ecoTableRowsState.materials.form4.section1.push(...userRows);
      }
      mirrorEcoEntryToWorkspaceSlots(collectEcoBundleFromDom());
      schedulePersistEconomicsWorkspace();
    }
    await saveEnterpriseSettings();

    const origSaveText = enterpriseParamsSave.innerHTML;
    enterpriseParamsSave.innerHTML = "✔ Сохранено!";
    enterpriseParamsSave.disabled = true;
    setTimeout(() => {
      enterpriseParamsSave.innerHTML = origSaveText;
      enterpriseParamsSave.disabled = false;
      closeEnterpriseParamsModal();
      if (typeof showToast === "function") {
        showToast("Параметры предприятия успешно сохранены", "success");
      }
    }, 400);
  });
  $("enterpriseParamsMaterialAddRow")?.addEventListener("click", () => {
    appendEnterpriseMaterialModalRow();
  });
  erpIntegrationModal?.addEventListener("click", (event) => {
    if (event.target === erpIntegrationModal) closeErpIntegrationModal();
  });
  $("erpModalCancel")?.addEventListener("click", closeErpIntegrationModal);
  $("erpModalSave")?.addEventListener("click", async () => {
    try {
      await saveErpSettingsFromModal();
    } catch (e) {
      log("ERP: " + (e.message || String(e)));
    }
  });
  $("erpTestBtn")?.addEventListener("click", async () => {
    try {
      await testErpConnection();
    } catch (e) {
      log("ERP: " + (e.message || String(e)));
    }
  });
  $("erpImportBtn")?.addEventListener("click", async () => {
    try {
      await runErpImportJob();
    } catch (e) {
      log("ERP: " + (e.message || String(e)));
    }
  });
  $("ecoClose")?.addEventListener("click", (e) => {
    e.preventDefault();
    e.stopPropagation();
    closeEconomicsParamsModal(false);
  });
  $("ecoPlannedCalcPreviewBtn")?.addEventListener("click", () => openPlannedCalcPreviewWarn());
  $("ecoSaveBtn")?.addEventListener("click", (e) => {
    e.preventDefault();
    const saveBtn = $("ecoSaveBtn");
    try {
      const bundle = collectEcoBundleFromDom();
      setEcoRawStorageEntry(bundle);
      void persistEconomicsWorkspaceToServer();
      syncEnterpriseSettingsFromEcoMaterials();
      log("Экономические параметры сохранены");
      showToast("Экономические параметры успешно сохранены", "success");
      const statusEl = $("ecoSaveStatus");
      if (statusEl) {
        statusEl.textContent = "Параметры сохранены";
        statusEl.style.opacity = "1";
        setTimeout(() => { if (statusEl) statusEl.style.opacity = "0"; }, 2500);
      }
      if (saveBtn) {
        const origText = saveBtn.textContent;
        saveBtn.textContent = "✓ Сохранено!";
        saveBtn.style.filter = "brightness(1.2)";
        setTimeout(() => {
          saveBtn.textContent = origText;
          saveBtn.style.filter = "";
          closeEconomicsParamsModal(false);
        }, 400);
      } else {
        closeEconomicsParamsModal(false);
      }
    } catch (err) {
      console.error("Ошибка сохранения экономических параметров:", err);
      showToast("Ошибка сохранения экономических параметров", "error");
      closeEconomicsParamsModal(false);
    }
  });
  bindEconomicsBackdropCloseOnce();
  wireEconomicsTableButtons();
  window.smartEngineerOpenEcoTable = ( tableName) => {
    openEcoTableModal(tableName);
  };
  economicsParamsModal?.querySelectorAll(".eco-mode-opt").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!(btn instanceof HTMLElement) || !btn.dataset.mode) return;
      syncEcoMode(btn.dataset.mode);
    });
  });
  $("ecoFileInput")?.addEventListener("change", (e) => {
    const input = e.target;
    if (!(input instanceof HTMLInputElement)) return;
    const file = input.files?.[0];
    const nameEl = $("ecoFileName");
    if (file && nameEl) nameEl.textContent = file.name;
    else if (nameEl) nameEl.textContent = "Файл не выбран";
  });
  $("ecoTableClose")?.addEventListener("click", closeEcoTableModal);
  $("ecoTableAddRow")?.addEventListener("click", addEcoTableRow);
  $("ecoTableSave")?.addEventListener("click", saveEcoTableModal);
  $("ecoTableModal")?.addEventListener("click", (event) => {
    if (event.target === $("ecoTableModal")) closeEcoTableModal();
  });
  window.smartEngineerApplyKorpusDemo = applyDemoKorpusWorkspaceSample;
  $("setupResetAllParamsBtn")?.addEventListener("click", async (e) => {
    const host = e.currentTarget?.closest?.(".analyze-setup-tooltip-host--narrow");
    e.currentTarget?.blur?.();
    suppressAnalyzeSetupTooltipHost(host);
    const confirmed = window.confirm("Вы уверены, что хотите сбросить все настроенные параметры анализа и выбранные файлы?");
    if (!confirmed) return;
    try {
      await resetAllWorkspaceParameters();
      if (typeof showToast === "function") showToast("Все параметры анализа успешно сброшены", "info");
    } catch (err) {
      log("Сброс параметров: " + (err.message || String(err)));
    } finally {
      suppressAnalyzeSetupTooltipHost(host);
    }
  });
  setupExecuteBtn?.addEventListener("click", () => {
    tryExecuteAnalysisFromSetup();
  });
  loadProjectClarifications();
  updateRequiredCounter();
  ensureEcoTableModalOnBody();
  bindAnalyzeSetupTooltipHosts();
  setInterval(updatePostAuthTime, 1000);
  updatePostAuthTime();
  window.addEventListener("popstate", () => {
    void applyRoute();
  });
  void applyRoute();
})();
