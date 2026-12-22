import { app } from "../../scripts/app.js";

app.registerExtension({
    name: "ComfyUI-Speech-Bubble.WidgetState",
    async nodeCreated(node) {
        if (node.comfyClass !== "SpeechBubbleNode") return;

        const tailDirWidget = node.widgets?.find(w => w.name === "tail_direction");
        if (!tailDirWidget) return;

        const targetWidgetNames = ["tail_target_x", "tail_target_y"];

        // tail_direction が target 以外のときはターゲット座標ウィジェットを無効化する
        const updateTailTargetState = () => {
            const shouldDisable = tailDirWidget.value !== "target";
            for (const name of targetWidgetNames) {
                const w = node.widgets?.find(widget => widget.name === name);
                if (!w) continue;
                w.disabled = shouldDisable;
                w.options = w.options || {};
                w.options.disabled = shouldDisable;
            }
            node.setDirtyCanvas?.(true, true);
            node.graph?.setDirtyCanvas?.(true, true);
        };

        // 値変更時に無効状態を同期
        const origCallback = tailDirWidget.callback;
        tailDirWidget.callback = function () {
            const res = origCallback?.apply(this, arguments);
            updateTailTargetState();
            return res;
        };

        // ワークフロー読み込み完了後に無効状態を同期
        const origOnConfigure = node.onConfigure;
        node.onConfigure = function () {
            const res = origOnConfigure?.apply(this, arguments);
            updateTailTargetState();
            return res;
        };

        // 初回生成時にも状態を反映
        updateTailTargetState();
    }
});
