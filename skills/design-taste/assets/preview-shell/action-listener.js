/* 可选引入：让独立原型响应对照页顶栏动作按钮，并在整页模式下把 ← → 方向键转给外层切稿。
   放 </body> 前：<script src="action-listener.js"></script>；不引入原型仍可独立裸开。 */
(function () {
  if (!window.parent || window.parent === window) return;

  window.addEventListener('message', function (e) {
    if (e.source !== window.parent) return;
    var d = e.data;
    if (d && d.type === 'preview-action' && typeof window.onPreviewAction === 'function') {
      window.onPreviewAction(d.key);
    }
  });

  window.addEventListener('keydown', function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    var t = e.target;
    if (t && (/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || t.isContentEditable)) return;
    try {
      window.parent.postMessage({ type: 'preview-key', dir: e.key === 'ArrowRight' ? 'next' : 'prev' }, '*');
    } catch (err) {}
  });
})();
