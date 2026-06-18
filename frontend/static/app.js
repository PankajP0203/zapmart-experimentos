"use strict";

function _typeof(o) { "@babel/helpers - typeof"; return _typeof = "function" == typeof Symbol && "symbol" == typeof Symbol.iterator ? function (o) { return typeof o; } : function (o) { return o && "function" == typeof Symbol && o.constructor === Symbol && o !== Symbol.prototype ? "symbol" : typeof o; }, _typeof(o); }
function ownKeys(e, r) { var t = Object.keys(e); if (Object.getOwnPropertySymbols) { var o = Object.getOwnPropertySymbols(e); r && (o = o.filter(function (r) { return Object.getOwnPropertyDescriptor(e, r).enumerable; })), t.push.apply(t, o); } return t; }
function _objectSpread(e) { for (var r = 1; r < arguments.length; r++) { var t = null != arguments[r] ? arguments[r] : {}; r % 2 ? ownKeys(Object(t), !0).forEach(function (r) { _defineProperty(e, r, t[r]); }) : Object.getOwnPropertyDescriptors ? Object.defineProperties(e, Object.getOwnPropertyDescriptors(t)) : ownKeys(Object(t)).forEach(function (r) { Object.defineProperty(e, r, Object.getOwnPropertyDescriptor(t, r)); }); } return e; }
function _defineProperty(e, r, t) { return (r = _toPropertyKey(r)) in e ? Object.defineProperty(e, r, { value: t, enumerable: !0, configurable: !0, writable: !0 }) : e[r] = t, e; }
function _toPropertyKey(t) { var i = _toPrimitive(t, "string"); return "symbol" == _typeof(i) ? i : i + ""; }
function _toPrimitive(t, r) { if ("object" != _typeof(t) || !t) return t; var e = t[Symbol.toPrimitive]; if (void 0 !== e) { var i = e.call(t, r || "default"); if ("object" != _typeof(i)) return i; throw new TypeError("@@toPrimitive must return a primitive value."); } return ("string" === r ? String : Number)(t); }
function _toConsumableArray(r) { return _arrayWithoutHoles(r) || _iterableToArray(r) || _unsupportedIterableToArray(r) || _nonIterableSpread(); }
function _nonIterableSpread() { throw new TypeError("Invalid attempt to spread non-iterable instance.\nIn order to be iterable, non-array objects must have a [Symbol.iterator]() method."); }
function _iterableToArray(r) { if ("undefined" != typeof Symbol && null != r[Symbol.iterator] || null != r["@@iterator"]) return Array.from(r); }
function _arrayWithoutHoles(r) { if (Array.isArray(r)) return _arrayLikeToArray(r); }
function _regenerator() { /*! regenerator-runtime -- Copyright (c) 2014-present, Facebook, Inc. -- license (MIT): https://github.com/babel/babel/blob/main/packages/babel-helpers/LICENSE */ var e, t, r = "function" == typeof Symbol ? Symbol : {}, n = r.iterator || "@@iterator", o = r.toStringTag || "@@toStringTag"; function i(r, n, o, i) { var c = n && n.prototype instanceof Generator ? n : Generator, u = Object.create(c.prototype); return _regeneratorDefine2(u, "_invoke", function (r, n, o) { var i, c, u, f = 0, p = o || [], y = !1, G = { p: 0, n: 0, v: e, a: d, f: d.bind(e, 4), d: function d(t, r) { return i = t, c = 0, u = e, G.n = r, a; } }; function d(r, n) { for (c = r, u = n, t = 0; !y && f && !o && t < p.length; t++) { var o, i = p[t], d = G.p, l = i[2]; r > 3 ? (o = l === n) && (u = i[(c = i[4]) ? 5 : (c = 3, 3)], i[4] = i[5] = e) : i[0] <= d && ((o = r < 2 && d < i[1]) ? (c = 0, G.v = n, G.n = i[1]) : d < l && (o = r < 3 || i[0] > n || n > l) && (i[4] = r, i[5] = n, G.n = l, c = 0)); } if (o || r > 1) return a; throw y = !0, n; } return function (o, p, l) { if (f > 1) throw TypeError("Generator is already running"); for (y && 1 === p && d(p, l), c = p, u = l; (t = c < 2 ? e : u) || !y;) { i || (c ? c < 3 ? (c > 1 && (G.n = -1), d(c, u)) : G.n = u : G.v = u); try { if (f = 2, i) { if (c || (o = "next"), t = i[o]) { if (!(t = t.call(i, u))) throw TypeError("iterator result is not an object"); if (!t.done) return t; u = t.value, c < 2 && (c = 0); } else 1 === c && (t = i["return"]) && t.call(i), c < 2 && (u = TypeError("The iterator does not provide a '" + o + "' method"), c = 1); i = e; } else if ((t = (y = G.n < 0) ? u : r.call(n, G)) !== a) break; } catch (t) { i = e, c = 1, u = t; } finally { f = 1; } } return { value: t, done: y }; }; }(r, o, i), !0), u; } var a = {}; function Generator() {} function GeneratorFunction() {} function GeneratorFunctionPrototype() {} t = Object.getPrototypeOf; var c = [][n] ? t(t([][n]())) : (_regeneratorDefine2(t = {}, n, function () { return this; }), t), u = GeneratorFunctionPrototype.prototype = Generator.prototype = Object.create(c); function f(e) { return Object.setPrototypeOf ? Object.setPrototypeOf(e, GeneratorFunctionPrototype) : (e.__proto__ = GeneratorFunctionPrototype, _regeneratorDefine2(e, o, "GeneratorFunction")), e.prototype = Object.create(u), e; } return GeneratorFunction.prototype = GeneratorFunctionPrototype, _regeneratorDefine2(u, "constructor", GeneratorFunctionPrototype), _regeneratorDefine2(GeneratorFunctionPrototype, "constructor", GeneratorFunction), GeneratorFunction.displayName = "GeneratorFunction", _regeneratorDefine2(GeneratorFunctionPrototype, o, "GeneratorFunction"), _regeneratorDefine2(u), _regeneratorDefine2(u, o, "Generator"), _regeneratorDefine2(u, n, function () { return this; }), _regeneratorDefine2(u, "toString", function () { return "[object Generator]"; }), (_regenerator = function _regenerator() { return { w: i, m: f }; })(); }
function _regeneratorDefine2(e, r, n, t) { var i = Object.defineProperty; try { i({}, "", {}); } catch (e) { i = 0; } _regeneratorDefine2 = function _regeneratorDefine(e, r, n, t) { function o(r, n) { _regeneratorDefine2(e, r, function (e) { return this._invoke(r, n, e); }); } r ? i ? i(e, r, { value: n, enumerable: !t, configurable: !t, writable: !t }) : e[r] = n : (o("next", 0), o("throw", 1), o("return", 2)); }, _regeneratorDefine2(e, r, n, t); }
function asyncGeneratorStep(n, t, e, r, o, a, c) { try { var i = n[a](c), u = i.value; } catch (n) { return void e(n); } i.done ? t(u) : Promise.resolve(u).then(r, o); }
function _asyncToGenerator(n) { return function () { var t = this, e = arguments; return new Promise(function (r, o) { var a = n.apply(t, e); function _next(n) { asyncGeneratorStep(a, r, o, _next, _throw, "next", n); } function _throw(n) { asyncGeneratorStep(a, r, o, _next, _throw, "throw", n); } _next(void 0); }); }; }
function _slicedToArray(r, e) { return _arrayWithHoles(r) || _iterableToArrayLimit(r, e) || _unsupportedIterableToArray(r, e) || _nonIterableRest(); }
function _nonIterableRest() { throw new TypeError("Invalid attempt to destructure non-iterable instance.\nIn order to be iterable, non-array objects must have a [Symbol.iterator]() method."); }
function _unsupportedIterableToArray(r, a) { if (r) { if ("string" == typeof r) return _arrayLikeToArray(r, a); var t = {}.toString.call(r).slice(8, -1); return "Object" === t && r.constructor && (t = r.constructor.name), "Map" === t || "Set" === t ? Array.from(r) : "Arguments" === t || /^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(t) ? _arrayLikeToArray(r, a) : void 0; } }
function _arrayLikeToArray(r, a) { (null == a || a > r.length) && (a = r.length); for (var e = 0, n = Array(a); e < a; e++) n[e] = r[e]; return n; }
function _iterableToArrayLimit(r, l) { var t = null == r ? null : "undefined" != typeof Symbol && r[Symbol.iterator] || r["@@iterator"]; if (null != t) { var e, n, i, u, a = [], f = !0, o = !1; try { if (i = (t = t.call(r)).next, 0 === l) { if (Object(t) !== t) return; f = !1; } else for (; !(f = (e = i.call(t)).done) && (a.push(e.value), a.length !== l); f = !0); } catch (r) { o = !0, n = r; } finally { try { if (!f && null != t["return"] && (u = t["return"](), Object(u) !== u)) return; } finally { if (o) throw n; } } return a; } }
function _arrayWithHoles(r) { if (Array.isArray(r)) return r; }
var _React = React,
  useState = _React.useState,
  useEffect = _React.useEffect,
  useRef = _React.useRef,
  useCallback = _React.useCallback;

// ── Constants ───────────────────────────────────────────────────────────────
var STAGES = ['signal', 'hypothesis', 'design', 'integrity', 'results', 'decision', 'content'];
var STAGE_LABEL = {
  signal: 'SIGNAL',
  hypothesis: 'HYPOTHESIS',
  design: 'DESIGN',
  integrity: 'INTEGRITY',
  results: 'RESULTS',
  decision: 'DECISION',
  content: 'CONTENT'
};
var AGENT_BORDER = {
  'zapmart-signal': 'border-red-500',
  'zapmart-hypothesis': 'border-yellow-400',
  'zapmart-design': 'border-blue-500',
  'zapmart-integrity': 'border-orange-500',
  'zapmart-results': 'border-purple-500',
  'zapmart-decision': 'border-green-500',
  'zapmart-content': 'border-pink-500'
};
var AGENT_ICON = {
  'zapmart-signal': '🔴',
  'zapmart-hypothesis': '🟡',
  'zapmart-design': '🔵',
  'zapmart-integrity': '⚠️',
  'zapmart-results': '📊',
  'zapmart-decision': '✅',
  'zapmart-content': '🎯'
};
var SIGNAL_LABEL = {
  conversion_drop: 'Conversion Drop',
  cart_abandonment_spike: 'Cart Abandonment',
  reorder_gap: 'Reorder Gap',
  category_demand_spike: 'Demand Spike'
};
var MSG_TO_STAGE = {
  anomaly_signal: 'signal',
  hypothesis_brief: 'hypothesis',
  experiment_spec: 'design',
  integrity_status: 'integrity',
  results_readout: 'results',
  go_decision: 'decision',
  content_package: 'content',
  learning_signal: 'content'
};

// ── Utils ────────────────────────────────────────────────────────────────────
function timeAgo(ts) {
  if (!ts) return '';
  var diff = (Date.now() - new Date(ts + (ts.endsWith('Z') ? '' : 'Z'))) / 1000;
  if (isNaN(diff) || diff < 0) return 'just now';
  if (diff < 60) return "".concat(Math.floor(diff), "s ago");
  if (diff < 3600) return "".concat(Math.floor(diff / 60), "m ago");
  return "".concat(Math.floor(diff / 3600), "h ago");
}
function fmtInr(n) {
  return n ? '₹' + Number(n).toLocaleString('en-IN') : '';
}
function statusBadge(status) {
  var s = status || '';
  if (!s || s === 'pending') return {
    cls: 'text-gray-500',
    label: '○ Pending'
  };
  if (s === 'HYPOTHESIS') return {
    cls: 'text-yellow-400',
    label: '💡 Hypothesizing'
  };
  if (s === 'DESIGNED') return {
    cls: 'text-blue-400',
    label: '📐 Designed'
  };
  if (s === 'INTEGRITY') return {
    cls: 'text-cyan-400',
    label: '🔍 Checking'
  };
  if (s === 'PAUSED') return {
    cls: 'text-orange-400',
    label: '⏸ Paused'
  };
  if (s === 'running') return {
    cls: 'text-blue-400',
    label: '● Running'
  };
  if (s === 'RESULTS_WIN') return {
    cls: 'text-green-400',
    label: '🏆 Win'
  };
  if (s === 'RESULTS_NO_WIN') return {
    cls: 'text-gray-400',
    label: '✗ No Win'
  };
  if (s === 'RESULTS_INCONCLUSIVE') return {
    cls: 'text-yellow-400',
    label: '? Inconclusive'
  };
  if (s === 'RESULTS_INVALID') return {
    cls: 'text-red-400',
    label: '⚠ Invalid'
  };
  if (s === 'DECISION_GO') return {
    cls: 'text-green-400',
    label: '→ Go'
  };
  if (s === 'DECISION_NO-GO') return {
    cls: 'text-gray-400',
    label: '✗ No Go'
  };
  if (s === 'DECISION_HUMAN_REVIEW') return {
    cls: 'text-yellow-400',
    label: '👤 Review'
  };
  if (s === 'DECISION_ARCHIVE') return {
    cls: 'text-gray-500',
    label: '📁 Archive'
  };
  if (s === 'COMPLETE') return {
    cls: 'text-green-300',
    label: '✓ Complete'
  };
  if (s === 'APPROVED') return {
    cls: 'text-green-400',
    label: '✓ Approved'
  };
  if (s === 'STOPPED') return {
    cls: 'text-red-400',
    label: '⏹ Stopped'
  };
  return {
    cls: 'text-gray-400',
    label: s
  };
}
function getStage(exp) {
  return exp.current_stage || 'signal';
}

// ── SignalCard ───────────────────────────────────────────────────────────────
function SignalCard(_ref) {
  var sig = _ref.sig;
  var p = typeof sig.payload === 'string' ? function () {
    try {
      return JSON.parse(sig.payload);
    } catch (_unused) {
      return {};
    }
  }() : sig.payload || {};
  var sev = p.severity || 'MEDIUM';
  var sevCls = sev === 'HIGH' ? 'bg-red-900 text-red-300' : sev === 'LOW' ? 'bg-blue-900 text-blue-300' : 'bg-yellow-900 text-yellow-300';
  return /*#__PURE__*/React.createElement("div", {
    className: "bg-gray-800 border border-gray-700 rounded-lg p-3 mb-2 flex-shrink-0"
  }, /*#__PURE__*/React.createElement("div", {
    className: "flex items-center justify-between mb-1"
  }, /*#__PURE__*/React.createElement("span", {
    className: "text-xs px-2 py-0.5 rounded font-medium ".concat(sevCls)
  }, sev), /*#__PURE__*/React.createElement("span", {
    className: "text-xs text-gray-500"
  }, timeAgo(sig.created_at))), /*#__PURE__*/React.createElement("div", {
    className: "text-sm font-medium text-white mb-0.5"
  }, SIGNAL_LABEL[p.signal_type] || p.signal_type, p.deviation_pct != null && /*#__PURE__*/React.createElement("span", {
    className: "ml-1 ".concat(p.deviation_pct < 0 ? 'text-red-400' : 'text-green-400')
  }, "(", p.deviation_pct > 0 ? '+' : '', p.deviation_pct, "%)")), /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-400 mb-0.5"
  }, p.category, p.dark_store && p.dark_store !== 'all' ? " \xB7 ".concat(p.dark_store) : ''), p.confidence != null && /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-500"
  }, "Conf: ", p.confidence), p.revenue_impact_estimate_inr && /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-500"
  }, fmtInr(p.revenue_impact_estimate_inr), " est."));
}

// ── ExperimentCard ───────────────────────────────────────────────────────────
function ExperimentCard(_ref2) {
  var exp = _ref2.exp,
    onViewContent = _ref2.onViewContent;
  var _useState = useState(null),
    _useState2 = _slicedToArray(_useState, 2),
    loading = _useState2[0],
    setLoading = _useState2[1];
  var badge = statusBadge(exp.status);
  var isPaused = exp.status === 'PAUSED';
  var isReview = exp.status === 'DECISION_HUMAN_REVIEW';
  var isContent = exp.current_stage === 'content' || exp.status === 'COMPLETE' || exp.status === 'APPROVED';
  function doAction(_x) {
    return _doAction.apply(this, arguments);
  }
  function _doAction() {
    _doAction = _asyncToGenerator(/*#__PURE__*/_regenerator().m(function _callee(action) {
      return _regenerator().w(function (_context) {
        while (1) switch (_context.p = _context.n) {
          case 0:
            setLoading(action);
            _context.p = 1;
            _context.n = 2;
            return fetch("/api/experiments/".concat(exp.experiment_id, "/human-action"), {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json'
              },
              body: JSON.stringify({
                action: action
              })
            });
          case 2:
            _context.p = 2;
            setLoading(null);
            return _context.f(2);
          case 3:
            return _context.a(2);
        }
      }, _callee, null, [[1,, 2, 3]]);
    }));
    return _doAction.apply(this, arguments);
  }
  return /*#__PURE__*/React.createElement("div", {
    className: "bg-gray-800 border border-gray-700 rounded-lg p-2 w-full mb-2"
  }, /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-500 mb-0.5 truncate"
  }, exp.experiment_id), /*#__PURE__*/React.createElement("div", {
    className: "text-xs font-semibold mb-1 ".concat(badge.cls)
  }, badge.label), /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-200 font-medium mb-1 line-clamp-1 leading-snug"
  }, exp.name), /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-600"
  }, timeAgo(exp.updated_at)), isPaused && /*#__PURE__*/React.createElement("div", {
    className: "mt-2 flex gap-1"
  }, /*#__PURE__*/React.createElement("button", {
    onClick: function onClick() {
      return doAction('resume');
    },
    disabled: !!loading,
    className: "flex-1 text-xs bg-green-700 hover:bg-green-600 disabled:opacity-50 text-white rounded px-1.5 py-1"
  }, loading === 'resume' ? 'Resuming…' : '▶ Resume'), /*#__PURE__*/React.createElement("button", {
    onClick: function onClick() {
      return doAction('stop');
    },
    disabled: !!loading,
    className: "text-xs bg-red-900 hover:bg-red-800 text-white rounded px-2 py-1"
  }, "\u23F9")), isReview && /*#__PURE__*/React.createElement("div", {
    className: "mt-2 flex gap-1"
  }, /*#__PURE__*/React.createElement("button", {
    onClick: function onClick() {
      return doAction('approve');
    },
    disabled: !!loading,
    className: "flex-1 text-xs bg-green-700 hover:bg-green-600 disabled:opacity-50 text-white rounded px-1.5 py-1"
  }, loading === 'approve' ? 'Approving…' : '✓ Approve'), /*#__PURE__*/React.createElement("button", {
    onClick: function onClick() {
      return doAction('override');
    },
    disabled: !!loading,
    className: "text-xs bg-gray-700 hover:bg-gray-600 text-white rounded px-2 py-1"
  }, "\u2717")), isContent && /*#__PURE__*/React.createElement("button", {
    onClick: function onClick() {
      return onViewContent(exp.experiment_id);
    },
    className: "mt-2 w-full text-xs bg-indigo-700 hover:bg-indigo-600 text-white rounded py-1"
  }, "\uD83D\uDCCB View Content"));
}

// ── ContentModal ─────────────────────────────────────────────────────────────
function ContentModal(_ref3) {
  var experimentId = _ref3.experimentId,
    onClose = _ref3.onClose;
  var _useState3 = useState(null),
    _useState4 = _slicedToArray(_useState3, 2),
    data = _useState4[0],
    setData = _useState4[1];
  var _useState5 = useState('personalized'),
    _useState6 = _slicedToArray(_useState5, 2),
    tab = _useState6[0],
    setTab = _useState6[1];
  var _useState7 = useState(true),
    _useState8 = _slicedToArray(_useState7, 2),
    loading = _useState8[0],
    setLoading = _useState8[1];
  useEffect(function () {
    fetch("/api/content/".concat(experimentId)).then(function (r) {
      return r.json();
    }).then(function (d) {
      setData(d);
      setLoading(false);
    })["catch"](function () {
      return setLoading(false);
    });
  }, [experimentId]);
  var p = (data === null || data === void 0 ? void 0 : data.payload) || {};
  var content = p.content || {};
  var rollout = p.rollout_plan || [];
  return /*#__PURE__*/React.createElement("div", {
    className: "fixed inset-0 bg-black/75 flex items-center justify-center z-50 p-4",
    onClick: function onClick(e) {
      return e.target === e.currentTarget && onClose();
    }
  }, /*#__PURE__*/React.createElement("div", {
    className: "bg-gray-900 border border-gray-700 rounded-xl w-full max-w-xl max-h-[88vh] overflow-y-auto shadow-2xl"
  }, /*#__PURE__*/React.createElement("div", {
    className: "flex items-start justify-between p-4 border-b border-gray-800 sticky top-0 bg-gray-900 z-10"
  }, /*#__PURE__*/React.createElement("div", null, /*#__PURE__*/React.createElement("div", {
    className: "font-semibold text-white text-sm"
  }, "\uD83D\uDCCB Generated Promotional Content"), /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-400 mt-0.5"
  }, experimentId, " \xB7 decision: ", p.decision)), /*#__PURE__*/React.createElement("button", {
    onClick: onClose,
    className: "text-gray-500 hover:text-white text-lg ml-4 flex-shrink-0"
  }, "\u2715")), loading && /*#__PURE__*/React.createElement("div", {
    className: "p-8 text-center text-gray-500 text-sm"
  }, "Loading content\u2026"), !loading && !data && /*#__PURE__*/React.createElement("div", {
    className: "p-8 text-center text-gray-500 text-sm"
  }, "Content not yet available."), !loading && data && /*#__PURE__*/React.createElement("div", {
    className: "p-4 space-y-5"
  }, content.push_notification && /*#__PURE__*/React.createElement("div", null, /*#__PURE__*/React.createElement("div", {
    className: "text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2"
  }, "Push Notification"), /*#__PURE__*/React.createElement("div", {
    className: "flex gap-1.5 mb-2"
  }, ['personalized', 'benefit-led', 'urgency-led'].map(function (t) {
    return /*#__PURE__*/React.createElement("button", {
      key: t,
      onClick: function onClick() {
        return setTab(t);
      },
      className: "text-xs px-2.5 py-1 rounded-full transition-colors ".concat(tab === t ? 'bg-indigo-600 text-white' : 'bg-gray-800 text-gray-400 hover:bg-gray-700')
    }, t.replace(/-/g, ' ').replace(/\b\w/g, function (c) {
      return c.toUpperCase();
    }));
  })), /*#__PURE__*/React.createElement("div", {
    className: "bg-gray-800 rounded-lg p-3 border border-gray-700"
  }, /*#__PURE__*/React.createElement("div", {
    className: "text-sm text-white leading-relaxed"
  }, tab === 'personalized' ? content.push_notification : /*#__PURE__*/React.createElement("span", {
    className: "text-gray-600 italic"
  }, "Variant not generated \u2014 only personalized copy produced in this run.")), tab === 'personalized' && /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-600 mt-1.5"
  }, content.push_notification.length, " chars"))), (content.homepage_banner || content.cart_banner) && /*#__PURE__*/React.createElement("div", null, /*#__PURE__*/React.createElement("div", {
    className: "text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2"
  }, content.homepage_banner ? 'Homepage Banner' : 'Cart Banner'), /*#__PURE__*/React.createElement("div", {
    className: "bg-gray-800 rounded-lg p-4 border border-gray-700"
  }, /*#__PURE__*/React.createElement("div", {
    className: "text-base font-semibold text-white leading-relaxed mb-3"
  }, content.homepage_banner || content.cart_banner), /*#__PURE__*/React.createElement("span", {
    className: "inline-block bg-indigo-600 text-white text-xs px-4 py-2 rounded-lg pointer-events-none select-none"
  }, "Shop Now \u2192"))), rollout.length > 0 && /*#__PURE__*/React.createElement("div", null, /*#__PURE__*/React.createElement("div", {
    className: "text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2"
  }, "Rollout Plan"), /*#__PURE__*/React.createElement("div", {
    className: "flex gap-2"
  }, rollout.map(function (r, i) {
    return /*#__PURE__*/React.createElement("div", {
      key: i,
      className: "flex-1 bg-gray-800 rounded-lg p-3 text-center border border-gray-700"
    }, /*#__PURE__*/React.createElement("div", {
      className: "text-xs text-gray-500 mb-1"
    }, "Stage ", r.stage), /*#__PURE__*/React.createElement("div", {
      className: "text-2xl font-bold text-white"
    }, r.pct, "%"), /*#__PURE__*/React.createElement("div", {
      className: "text-xs text-gray-500 mt-1"
    }, "Day +", r.day));
  }))), (p.channels || []).length > 0 && /*#__PURE__*/React.createElement("div", null, /*#__PURE__*/React.createElement("div", {
    className: "text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2"
  }, "Targeting"), /*#__PURE__*/React.createElement("div", {
    className: "flex flex-wrap gap-2"
  }, (p.channels || []).map(function (ch) {
    return /*#__PURE__*/React.createElement("span", {
      key: ch,
      className: "bg-indigo-950 text-indigo-300 border border-indigo-800 text-xs px-2.5 py-1 rounded-full"
    }, ch.replace(/_/g, ' '));
  }), /*#__PURE__*/React.createElement("span", {
    className: "bg-green-950 text-green-300 border border-green-800 text-xs px-2.5 py-1 rounded-full"
  }, "A/B test \u2713"))))));
}

// ── TraceEntry ────────────────────────────────────────────────────────────────
function TraceEntry(_ref4) {
  var msg = _ref4.msg,
    isNew = _ref4.isNew;
  var _useState9 = useState(false),
    _useState0 = _slicedToArray(_useState9, 2),
    open = _useState0[0],
    setOpen = _useState0[1];
  var agent = msg.agent || '';
  var borderCls = AGENT_BORDER[agent] || 'border-gray-600';
  var icon = AGENT_ICON[agent] || '🤖';
  var mt = (msg.message_type || '').replace(/_/g, ' ');
  return /*#__PURE__*/React.createElement("div", {
    className: "border-l-4 ".concat(borderCls, " bg-gray-800 rounded-r-lg p-2 mb-2 ").concat(isNew ? 'flash' : '')
  }, /*#__PURE__*/React.createElement("div", {
    className: "flex items-center justify-between mb-1"
  }, /*#__PURE__*/React.createElement("span", {
    className: "text-xs font-semibold text-gray-200"
  }, icon, " ", agent.replace('zapmart-', '')), /*#__PURE__*/React.createElement("span", {
    className: "text-xs text-gray-600"
  }, timeAgo(msg.timestamp))), /*#__PURE__*/React.createElement("span", {
    className: "inline-block text-xs bg-gray-700 text-gray-300 px-1.5 py-0.5 rounded mb-1"
  }, mt), msg.reasoning_trace && /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-400 italic leading-relaxed mb-1 line-clamp-2"
  }, msg.reasoning_trace), /*#__PURE__*/React.createElement("button", {
    onClick: function onClick() {
      return setOpen(function (o) {
        return !o;
      });
    },
    className: "text-xs text-gray-600 hover:text-gray-400 transition-colors"
  }, open ? '▲ hide' : '▼ payload'), open && /*#__PURE__*/React.createElement("pre", {
    className: "mt-1 bg-gray-900 text-xs text-gray-400 rounded p-2 max-h-40 overflow-y-auto whitespace-pre-wrap break-all"
  }, JSON.stringify(msg.payload, null, 2)));
}

// ── App ───────────────────────────────────────────────────────────────────────
function App() {
  var _useState1 = useState([]),
    _useState10 = _slicedToArray(_useState1, 2),
    signals = _useState10[0],
    setSignals = _useState10[1];
  var _useState11 = useState({}),
    _useState12 = _slicedToArray(_useState11, 2),
    experiments = _useState12[0],
    setExperiments = _useState12[1];
  var _useState13 = useState([]),
    _useState14 = _slicedToArray(_useState13, 2),
    trace = _useState14[0],
    setTrace = _useState14[1];
  var _useState15 = useState(false),
    _useState16 = _slicedToArray(_useState15, 2),
    sseOk = _useState16[0],
    setSseOk = _useState16[1];
  var _useState17 = useState({}),
    _useState18 = _slicedToArray(_useState17, 2),
    trigState = _useState18[0],
    setTrigState = _useState18[1];
  var _useState19 = useState({
      open: false,
      id: null
    }),
    _useState20 = _slicedToArray(_useState19, 2),
    modal = _useState20[0],
    setModal = _useState20[1];
  var _useState21 = useState([]),
    _useState22 = _slicedToArray(_useState21, 2),
    feed = _useState22[0],
    setFeed = _useState22[1];
  var _useState23 = useState(true),
    _useState24 = _slicedToArray(_useState23, 2),
    feedOpen = _useState24[0],
    setFeedOpen = _useState24[1];
  var _useState25 = useState(new Set()),
    _useState26 = _slicedToArray(_useState25, 2),
    newIds = _useState26[0],
    setNewIds = _useState26[1];
  var _useState27 = useState(false),
    _useState28 = _slicedToArray(_useState27, 2),
    resetting = _useState28[0],
    setResetting = _useState28[1];
  var traceEndRef = useRef(null);
  var esRef = useRef(null);

  // SSE connection with auto-reconnect
  useEffect(function () {
    var destroyed = false;
    function connect() {
      if (destroyed) return;
      var es = new EventSource('/api/band/messages');
      esRef.current = es;
      es.onopen = function () {
        return setSseOk(true);
      };
      es.onerror = function () {
        setSseOk(false);
        es.close();
        if (!destroyed) setTimeout(connect, 3000);
      };
      es.onmessage = function (e) {
        try {
          var msg = JSON.parse(e.data);
          if (!msg.agent) return; // skip heartbeats
          var uid = (msg.timestamp || '') + (msg.agent || '') + (msg.experiment_id || '');
          setTrace(function (prev) {
            return [].concat(_toConsumableArray(prev), [_objectSpread(_objectSpread({}, msg), {}, {
              _uid: uid
            })]).slice(-100);
          });
          setNewIds(function (prev) {
            var n = new Set(prev);
            n.add(uid);
            setTimeout(function () {
              return setNewIds(function (p) {
                var q = new Set(p);
                q["delete"](uid);
                return q;
              });
            }, 1500);
            return n;
          });
        } catch (_unused2) {}
      };
    }
    connect();
    return function () {
      var _esRef$current;
      destroyed = true;
      (_esRef$current = esRef.current) === null || _esRef$current === void 0 || _esRef$current.close();
    };
  }, []);

  // Auto-scroll trace to bottom
  useEffect(function () {
    var _traceEndRef$current;
    (_traceEndRef$current = traceEndRef.current) === null || _traceEndRef$current === void 0 || _traceEndRef$current.scrollIntoView({
      behavior: 'smooth'
    });
  }, [trace.length]);

  // Poll signals + pipeline
  useEffect(function () {
    function poll() {
      return _poll.apply(this, arguments);
    }
    function _poll() {
      _poll = _asyncToGenerator(/*#__PURE__*/_regenerator().m(function _callee2() {
        var _yield$Promise$all, _yield$Promise$all2, sr, er, list, _t, _t2;
        return _regenerator().w(function (_context2) {
          while (1) switch (_context2.p = _context2.n) {
            case 0:
              _context2.p = 0;
              _context2.n = 1;
              return Promise.all([fetch('/api/signals'), fetch('/api/pipeline-status')]);
            case 1:
              _yield$Promise$all = _context2.v;
              _yield$Promise$all2 = _slicedToArray(_yield$Promise$all, 2);
              sr = _yield$Promise$all2[0];
              er = _yield$Promise$all2[1];
              if (!sr.ok) {
                _context2.n = 3;
                break;
              }
              _t = setSignals;
              _context2.n = 2;
              return sr.json();
            case 2:
              _t(_context2.v.slice(0, 10));
            case 3:
              if (!er.ok) {
                _context2.n = 5;
                break;
              }
              _context2.n = 4;
              return er.json();
            case 4:
              list = _context2.v;
              setExperiments(Object.fromEntries(list.map(function (e) {
                return [e.experiment_id, e];
              })));
            case 5:
              _context2.n = 7;
              break;
            case 6:
              _context2.p = 6;
              _t2 = _context2.v;
            case 7:
              return _context2.a(2);
          }
        }, _callee2, null, [[0, 6]]);
      }));
      return _poll.apply(this, arguments);
    }
    poll();
    var id = setInterval(poll, 2000);
    return function () {
      return clearInterval(id);
    };
  }, []);

  // Poll learning feed
  useEffect(function () {
    function poll() {
      return _poll2.apply(this, arguments);
    }
    function _poll2() {
      _poll2 = _asyncToGenerator(/*#__PURE__*/_regenerator().m(function _callee3() {
        var r, _t3, _t4;
        return _regenerator().w(function (_context3) {
          while (1) switch (_context3.p = _context3.n) {
            case 0:
              _context3.p = 0;
              _context3.n = 1;
              return fetch('/api/learning-feed');
            case 1:
              r = _context3.v;
              if (!r.ok) {
                _context3.n = 3;
                break;
              }
              _t3 = setFeed;
              _context3.n = 2;
              return r.json();
            case 2:
              _t3(_context3.v);
            case 3:
              _context3.n = 5;
              break;
            case 4:
              _context3.p = 4;
              _t4 = _context3.v;
            case 5:
              return _context3.a(2);
          }
        }, _callee3, null, [[0, 4]]);
      }));
      return _poll2.apply(this, arguments);
    }
    poll();
    var id = setInterval(poll, 5000);
    return function () {
      return clearInterval(id);
    };
  }, []);
  function resetDemo() {
    return _resetDemo.apply(this, arguments);
  }
  function _resetDemo() {
    _resetDemo = _asyncToGenerator(/*#__PURE__*/_regenerator().m(function _callee4() {
      var _t5;
      return _regenerator().w(function (_context4) {
        while (1) switch (_context4.p = _context4.n) {
          case 0:
            setResetting(true);
            _context4.p = 1;
            _context4.n = 2;
            return fetch('/api/reset', {
              method: 'POST'
            });
          case 2:
            _context4.n = 4;
            break;
          case 3:
            _context4.p = 3;
            _t5 = _context4.v;
          case 4:
            window.location.reload();
          case 5:
            return _context4.a(2);
        }
      }, _callee4, null, [[1, 3]]);
    }));
    return _resetDemo.apply(this, arguments);
  }
  function triggerScenario(_x2) {
    return _triggerScenario.apply(this, arguments);
  }
  function _triggerScenario() {
    _triggerScenario = _asyncToGenerator(/*#__PURE__*/_regenerator().m(function _callee5(id) {
      var r, _t6;
      return _regenerator().w(function (_context5) {
        while (1) switch (_context5.p = _context5.n) {
          case 0:
            setTrigState(function (p) {
              return _objectSpread(_objectSpread({}, p), {}, _defineProperty({}, id, 'loading'));
            });
            _context5.p = 1;
            _context5.n = 2;
            return fetch("/api/scenario/".concat(id, "/trigger"), {
              method: 'POST'
            });
          case 2:
            r = _context5.v;
            setTrigState(function (p) {
              return _objectSpread(_objectSpread({}, p), {}, _defineProperty({}, id, r.ok ? 'triggered' : 'idle'));
            });
            if (r.ok) setTimeout(function () {
              return setTrigState(function (p) {
                return _objectSpread(_objectSpread({}, p), {}, _defineProperty({}, id, 'idle'));
              });
            }, 2000);
            _context5.n = 4;
            break;
          case 3:
            _context5.p = 3;
            _t6 = _context5.v;
            setTrigState(function (p) {
              return _objectSpread(_objectSpread({}, p), {}, _defineProperty({}, id, 'idle'));
            });
          case 4:
            return _context5.a(2);
        }
      }, _callee5, null, [[1, 3]]);
    }));
    return _triggerScenario.apply(this, arguments);
  }
  var expList = Object.values(experiments);
  var SCENARIOS = [{
    id: 1,
    label: 'Dairy Drop'
  }, {
    id: 2,
    label: 'Cart Abandonment'
  }, {
    id: 3,
    label: 'Reorder Gap'
  }];
  return /*#__PURE__*/React.createElement("div", {
    className: "h-screen flex flex-col bg-gray-950 overflow-hidden"
  }, /*#__PURE__*/React.createElement("header", {
    className: "h-14 bg-gray-900 border-b border-gray-800 flex items-center px-4 gap-3 flex-shrink-0"
  }, /*#__PURE__*/React.createElement("div", {
    className: "font-bold text-white text-sm whitespace-nowrap"
  }, "\u26A1 ZapMart ExperimentOS"), /*#__PURE__*/React.createElement("div", {
    className: "flex gap-2 flex-1 justify-center"
  }, SCENARIOS.map(function (sc) {
    var ts = trigState[sc.id];
    return /*#__PURE__*/React.createElement("button", {
      key: sc.id,
      onClick: function onClick() {
        return triggerScenario(sc.id);
      },
      disabled: ts === 'loading' || ts === 'triggered',
      className: "text-xs px-3 py-1.5 rounded font-medium transition-all disabled:opacity-60\n                  ".concat(ts === 'triggered' ? 'bg-green-700 text-white' : ts === 'loading' ? 'bg-gray-600 text-gray-300' : 'bg-gray-700 hover:bg-gray-600 text-white')
    }, ts === 'triggered' ? "S".concat(sc.id, " Triggered \u2713") : ts === 'loading' ? 'Triggering…' : "Scenario ".concat(sc.id, ": ").concat(sc.label));
  })), /*#__PURE__*/React.createElement("div", {
    className: "flex items-center gap-3 flex-shrink-0"
  }, /*#__PURE__*/React.createElement("div", {
    className: "flex items-center gap-1.5"
  }, /*#__PURE__*/React.createElement("div", {
    className: "w-2 h-2 rounded-full flex-shrink-0 ".concat(sseOk ? 'bg-green-400 pulse-dot' : 'bg-red-500')
  }), /*#__PURE__*/React.createElement("span", {
    className: "text-xs font-medium ".concat(sseOk ? 'text-green-400' : 'text-red-400')
  }, sseOk ? 'LIVE' : 'DISCONNECTED')), /*#__PURE__*/React.createElement("button", {
    onClick: resetDemo,
    disabled: resetting,
    className: "text-xs px-2 py-1 rounded bg-gray-700 hover:bg-gray-600 text-white disabled:opacity-50 transition-colors"
  }, resetting ? 'Resetting…' : '↺ Reset'))), /*#__PURE__*/React.createElement("div", {
    className: "flex flex-1 overflow-hidden"
  }, /*#__PURE__*/React.createElement("div", {
    className: "w-1/5 min-w-0 border-r border-gray-800 flex flex-col overflow-hidden"
  }, /*#__PURE__*/React.createElement("div", {
    className: "px-3 py-2 border-b border-gray-800 flex items-center gap-2 flex-shrink-0"
  }, /*#__PURE__*/React.createElement("span", {
    className: "text-xs font-semibold text-gray-300 uppercase tracking-wide"
  }, "Signal Feed"), /*#__PURE__*/React.createElement("span", {
    className: "bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full"
  }, signals.length)), /*#__PURE__*/React.createElement("div", {
    className: "flex-1 overflow-y-auto p-3"
  }, signals.length === 0 ? /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-600 text-center mt-10 leading-relaxed"
  }, "No signals yet.", /*#__PURE__*/React.createElement("br", null), "Click a scenario button", /*#__PURE__*/React.createElement("br", null), "to begin.") : signals.map(function (sig) {
    return /*#__PURE__*/React.createElement(SignalCard, {
      key: sig.id || sig.created_at,
      sig: sig
    });
  }))), /*#__PURE__*/React.createElement("div", {
    className: "flex-1 min-w-0 flex flex-col overflow-hidden border-r border-gray-800"
  }, /*#__PURE__*/React.createElement("div", {
    className: "px-3 py-2 border-b border-gray-800 flex-shrink-0"
  }, /*#__PURE__*/React.createElement("span", {
    className: "text-xs font-semibold text-gray-300 uppercase tracking-wide"
  }, "Pipeline Board")), /*#__PURE__*/React.createElement("div", {
    className: "flex-1 overflow-y-auto p-2"
  }, /*#__PURE__*/React.createElement("div", {
    className: "flex gap-2 h-full"
  }, STAGES.map(function (stage) {
    var cards = expList.filter(function (e) {
      return getStage(e) === stage;
    });
    return /*#__PURE__*/React.createElement("div", {
      key: stage,
      className: "flex flex-col flex-1 min-w-0"
    }, /*#__PURE__*/React.createElement("div", {
      className: "flex items-center gap-1.5 mb-2 px-0.5"
    }, /*#__PURE__*/React.createElement("span", {
      className: "text-xs text-gray-500 uppercase font-semibold tracking-wider"
    }, STAGE_LABEL[stage]), cards.length > 0 && /*#__PURE__*/React.createElement("span", {
      className: "bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full leading-none"
    }, cards.length)), /*#__PURE__*/React.createElement("div", {
      className: "space-y-2 flex-1"
    }, cards.map(function (exp) {
      return /*#__PURE__*/React.createElement(ExperimentCard, {
        key: exp.experiment_id,
        exp: exp,
        onViewContent: function onViewContent(id) {
          return setModal({
            open: true,
            id: id
          });
        }
      });
    })));
  }))), /*#__PURE__*/React.createElement("div", {
    className: "border-t border-gray-800 flex-shrink-0"
  }, /*#__PURE__*/React.createElement("button", {
    onClick: function onClick() {
      return setFeedOpen(function (o) {
        return !o;
      });
    },
    className: "w-full px-3 py-2 flex items-center gap-2 hover:bg-gray-900 transition-colors"
  }, /*#__PURE__*/React.createElement("span", {
    className: "text-xs font-semibold text-gray-300 uppercase tracking-wide"
  }, "\uD83D\uDCDA Learning Feed"), /*#__PURE__*/React.createElement("span", {
    className: "bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full"
  }, feed.length), /*#__PURE__*/React.createElement("span", {
    className: "ml-auto text-gray-600 text-xs"
  }, feedOpen ? '▼' : '▲')), feedOpen && /*#__PURE__*/React.createElement("div", {
    className: "max-h-28 overflow-y-auto"
  }, feed.length === 0 ? /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-600 px-3 py-2"
  }, "No learnings yet.") : feed.map(function (lf, i) {
    var isWin = lf.result === 'WIN';
    return /*#__PURE__*/React.createElement("div", {
      key: i,
      className: "flex items-center gap-2 text-xs px-3 py-1.5 border-b border-gray-800 last:border-0"
    }, /*#__PURE__*/React.createElement("span", {
      className: "text-gray-300 truncate",
      style: {
        maxWidth: 120
      }
    }, (lf.intervention || '').replace(/_/g, ' ')), /*#__PURE__*/React.createElement("span", {
      className: "flex-shrink-0 px-1.5 py-0.5 rounded text-xs ".concat(isWin ? 'bg-green-900 text-green-300' : 'bg-gray-800 text-gray-500')
    }, lf.result), lf.lift_pct != null && /*#__PURE__*/React.createElement("span", {
      className: "flex-shrink-0 ".concat(isWin ? 'text-green-400' : 'text-gray-500')
    }, "+", lf.lift_pct, "%"), /*#__PURE__*/React.createElement("span", {
      className: "text-gray-600 truncate text-xs"
    }, lf.experiment_id));
  })))), /*#__PURE__*/React.createElement("div", {
    className: "w-1/5 min-w-0 flex flex-col overflow-hidden"
  }, /*#__PURE__*/React.createElement("div", {
    className: "px-3 py-2 border-b border-gray-800 flex items-center gap-2 flex-shrink-0"
  }, /*#__PURE__*/React.createElement("span", {
    className: "text-xs font-semibold text-gray-300 uppercase tracking-wide"
  }, "Agent Trace"), /*#__PURE__*/React.createElement("span", {
    className: "bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full"
  }, trace.length)), /*#__PURE__*/React.createElement("div", {
    className: "flex-1 overflow-y-auto p-3"
  }, trace.length === 0 ? /*#__PURE__*/React.createElement("div", {
    className: "text-xs text-gray-600 text-center mt-10 leading-relaxed"
  }, "Waiting for", /*#__PURE__*/React.createElement("br", null), "agent messages\u2026") : trace.map(function (msg, i) {
    return /*#__PURE__*/React.createElement(TraceEntry, {
      key: msg._uid || i,
      msg: msg,
      isNew: newIds.has(msg._uid || '')
    });
  }), /*#__PURE__*/React.createElement("div", {
    ref: traceEndRef
  })))), modal.open && /*#__PURE__*/React.createElement(ContentModal, {
    experimentId: modal.id,
    onClose: function onClose() {
      return setModal({
        open: false,
        id: null
      });
    }
  }));
}
ReactDOM.createRoot(document.getElementById('root')).render(/*#__PURE__*/React.createElement(App, null));
