// --- Configuration ---
// FastAPIサーバーのベースURL
const API_BASE_URL = 'http://localhost:8000'; 


/**
 * 攻撃性チェックAPIを呼び出します。
 * @param {string} token - ユーザーの認証トークン。
 * @param {string} message - チェックするメッセージ。
 * @param {function} setError - エラーメッセージを設定する関数。
 * @returns {Promise<{is_aggressive: boolean, reason: string} | null>} - チェック結果、またはエラー時はnull。
 */
export const checkAggression = async (token, message, setError) => {
    // トークンがない場合はAPIコールせず、デフォルト値を返す
    if (!token) {
        setError("認証トークンがありません。ログインしてください。");
        return null;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/message/check_aggression`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ message: message })
        });

        if (!response.ok) {
             const errorDetail = await response.json();
             // 401 Unauthorizedなどの具体的なエラーメッセージをユーザーに伝える
             const detail = errorDetail.detail || `トーン判定に失敗しました (ステータス: ${response.status})`;
             throw new Error(detail);
        }

        const data = await response.json();
        return data; // { is_aggressive: bool, reason: str }
    } catch (e) {
        console.error("Aggression Check Error:", e);
        setError(`トーン判定エラー: ${e.message}`);
        return null;
    }
};

/**
 * メッセージ変換APIを呼び出します。
 * * @param {string} token - ユーザーの認証トークン。
 * @param {string} message - 変換する元のメッセージ。
 * @param {function} setError - エラーメッセージを設定する関数。
 * @returns {Promise<string | null>} - 変換されたメッセージ文字列、またはエラー時はnull。
 */
export const convertMessage = async (token, message, setError) => {
    // トークンがない場合はAPIコールせず、nullを返す
    if (!token) {
        setError("認証トークンがありません。ログインしてください。");
        return null;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/message/convert`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ message: message })
        });

        if (!response.ok) {
            const errorDetail = await response.json();
            const detail = errorDetail.detail || `メッセージ変換に失敗しました (ステータス: ${response.status})`;
            throw new Error(detail);
        }

        const data = await response.json();
        return data.converted_message;
    } catch (e) {
        console.error("Conversion Error:", e);
        setError(`メッセージ変換エラー: ${e.message}`);
        return null;
    }
};