// 复制到项目 .tmp/ui-preview/config.js 使用。两种 layout 二选一：
//
// 1) layout: "page" —— 比整页视觉母题：一次全屏显示一稿，底部常显中性浮胶囊点选或 ← → 切换。
//    URL 锚点记住当前稿，改稿后按 F5 原地刷新不跳回第一稿；隐藏页通过原生 inert 隔离并保留滚动现场。
// window.PREVIEW = {
//   layout: "page",
//   title: "深空信标落地页 · 3 个整页方向",
//   items: [
//     { label: "A · 刻度盘", file: "plan-a.html" },
//     { label: "B · 纸面年鉴", file: "plan-b.html" },
//     { label: "C · 星图横卷", file: "plan-c.html" }
//   ]
// };

// 2) layout: "columns" —— 比按钮样式 / 局部交互 / 局部信息呈现 / 移动端卡片：N 个方案同页并排摊开，鼠标直接点。
//    height 按内容给合身静态高度（默认 420px，device: "mobile" 时默认 760px，支持单项覆盖，超出框内滚动）；窄屏纯 CSS 自动折行。
//    移动端或定宽卡片配 device: "mobile"（自动 375px 手机框）或 frameWidth: 390，不按桌面 1fr 拉宽。
//    多方案共用同一套模拟数据与骨架时，可直接复用同一原型文件并用 ?v=a / ?v=b 区分方案，避免多份副本同步漂移。
//    actions 点击后广播 key 给各列：
//      - 互斥状态组（正常/悬停/加载/禁用）：配 toggle: true（默认项加 active: true）保留选中态；
//      - 普通动作（触发/报错/重置）：不配 toggle；key 为 "reset" 或配 reset: true 时自动复位状态高亮。
//    深色原型配 darkShell: true，顶栏与按钮自动切深色高对比主题。
window.PREVIEW = {
  layout: "columns",
  title: "设置页保存按钮 · 样式与反馈对比",
  description: "三列是同一个设置卡片上下文，点各列内按钮可单独试，也可点右上角按钮同步演示。",
  columns: 3,
  // device: "mobile", // 移动端页面或卡片取消注释，固定 375px 手机框
  height: 320,
  actions: [
    { label: "正常", key: "normal", toggle: true, active: true },
    { label: "加载中", key: "loading", toggle: true },
    { label: "模拟校验失败", key: "error" },
    { label: "重置", key: "reset" }
  ],
  items: [
    { label: "方案 A", note: "原地状态替换", file: "btn.html?v=a" },
    { label: "方案 B", note: "抽屉二次确认", file: "btn.html?v=b" },
    { label: "方案 C", note: "轻提示可撤销", file: "btn.html?v=c" }
  ]
};
