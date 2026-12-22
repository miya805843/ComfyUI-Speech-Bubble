import { app } from "../../scripts/app.js";

app.registerExtension({
    name: "ComfyUI-Speech-Bubble.WidgetState",
    async nodeCreated(node) {
        if (node.comfyClass !== "SpeechBubbleNode") return;

        const tailDirWidget = node.widgets?.find(w => w.name === "tail_direction");
        const bubbleTypeWidget = node.widgets?.find(w => w.name === "bubble_type");
        if (!tailDirWidget && !bubbleTypeWidget) return;

        const setDisabled = (name, disabled) => {
            const w = node.widgets?.find(widget => widget.name === name);
            if (!w) return;
            w.disabled = disabled;
            w.options = w.options || {};
            w.options.disabled = disabled;
        };

        // 選択モードに応じて未使用パラメータのウィジェットを無効化する
        const updateWidgetStates = () => {
            const tailDir = tailDirWidget?.value;
            const bubbleType = bubbleTypeWidget?.value;

            const isTailNone = tailDir === "none";
            const isTargetMode = tailDir === "target";
            const isProceduralShape = bubbleType === "thought" || bubbleType === "shout";
            const isPolygonTailBubble = bubbleType === "ellipse" || bubbleType === "rounded_rect";

            // しっぽ関連
            setDisabled("tail_target_x", !isTargetMode);
            setDisabled("tail_target_y", !isTargetMode);
            setDisabled("tail_length", isTailNone);
            setDisabled("tail_width", isTailNone || !isPolygonTailBubble);

            // ランダム形状（thought / shout）関連
            setDisabled("thought_bump_size", !isProceduralShape);
            setDisabled("seed", !isProceduralShape);
            setDisabled("control_after_generate", !isProceduralShape);

            node.setDirtyCanvas?.(true, true);
            node.graph?.setDirtyCanvas?.(true, true);
        };

        const wrapCallback = (widget) => {
            if (!widget) return;
            const origCallback = widget.callback;
            widget.callback = function () {
                const res = origCallback?.apply(this, arguments);
                updateWidgetStates();
                return res;
            };
        };

        // 値変更時に無効状態を同期
        wrapCallback(tailDirWidget);
        wrapCallback(bubbleTypeWidget);

        // ワークフロー読み込み完了後に無効状態を同期
        const origOnConfigure = node.onConfigure;
        node.onConfigure = function () {
            const res = origOnConfigure?.apply(this, arguments);
            updateWidgetStates();
            return res;
        };

        // 初回生成時および制御ウィジェット後続追加時に状態を反映
        updateWidgetStates();
        setTimeout(updateWidgetStates, 0);
    }
});
