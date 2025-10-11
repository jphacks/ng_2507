import { useState, useCallback } from 'react';

/**
 * useMessageProcessor
 * メッセージの入力、変換結果、および処理ロジックを管理するカスタムフック。
 * @param {string | null} token - ユーザーの認証トークン。
 * @param {function} setIsLoading - グローバルなローディング状態を更新する関数。
 * @param {function} setError - グローバルなエラー状態を更新する関数。
 * @param {function} checkAggression - 攻撃性チェックのAPI関数 (App.jsxから渡される)。
 * @param {function} convertMessage - メッセージ変換のAPI関数 (App.jsxから渡される)。
 */
export const useMessageProcessor = (token, setIsLoading, setError, checkAggression, convertMessage) => {
    // ユーザーが入力した元のメッセージ
    const [originalMessage, setOriginalMessage] = useState("");
    // AIによって変換された、またはチェック後にOKとされた最終メッセージ
    const [convertedMessage, setConvertedMessage] = useState("");
    // 攻撃性チェックの結果 ({ is_aggressive: bool, reason: str })
    const [aggressionResult, setAggressionResult] = useState({ is_aggressive: false, reason: "" });

    // メッセージ処理のメインロジック（ボタンクリックで実行される）
    const handleProcessMessage = useCallback(async () => {
        // 未入力または未認証の場合は処理をスキップ
        if (!originalMessage.trim() || !token) return;

        // 処理開始時に状態をリセット
        setIsLoading(true);
        setConvertedMessage("");
        setAggressionResult({ is_aggressive: false, reason: "" });
        setError(null);
        
        try {
            // 1. 攻撃性チェックを実行
            const checkResult = await checkAggression(token, originalMessage, setError);
            if (!checkResult) return; // エラー処理はcheckAggression内で完結
            setAggressionResult(checkResult);

            let finalMessage = originalMessage;

            // 2. 攻撃的である場合のみ、変換APIを呼び出す
            if (checkResult.is_aggressive) {
                const converted = await convertMessage(token, originalMessage, setError);
                if (!converted) return; // エラー処理はconvertMessage内で完結
                finalMessage = converted;
            }
            
            // 3. 最終結果を状態にセットしてUIに表示
            setConvertedMessage(finalMessage);

        } catch (e) {
            setError("メッセージ処理中に予期せぬエラーが発生しました。");
            console.error("Processing Error:", e);
        } finally {
            setIsLoading(false);
        }
    }, [originalMessage, token, setIsLoading, setError, checkAggression, convertMessage]); 
    // 依存関係には、外部から渡されたAPI関数も含める

    return {
        originalMessage, 
        setOriginalMessage,
        convertedMessage, 
        aggressionResult, 
        handleProcessMessage
    };
};

