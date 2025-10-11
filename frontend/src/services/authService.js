// --- Configuration ---
// FastAPIサーバーのベースURL
const API_BASE_URL = 'http://localhost:8000'; 

/**
 * ユーザー登録APIを呼び出します。
 * @param {object} formData - 登録データ (email, password, role, dates, etc.)。
 * @param {function} setError - エラーメッセージを設定する関数。
 * @returns {Promise<{token: string, userId: number, message: string} | null>} - 成功時の認証情報、またはエラー時はnull。
 */
export const registerUser = async (formData, setError) => {
    try {
        const response = await fetch(`${API_BASE_URL}/user`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (!response.ok) {
            // バックエンド (routers/users.py) のエラーメッセージをそのまま表示
            const detail = data.detail || "登録に失敗しました。";
            throw new Error(detail);
        }
        
        // FastAPIの応答: UserProfileモデルのフィールド (access_token, user_id, message)
        return { 
            token: data.access_token, 
            userId: data.user_id, 
            message: data.message,
            role: data.role // 役割も取得
        };
    } catch (e) {
        console.error("Registration Error:", e);
        // エラーをよりユーザーフレンドリーな形式で表示
        setError(`登録エラー: ${e.message}`);
        return null;
    }
};

/**
 * ユーザーログインAPIを呼び出します。
 * @param {string} email - ユーザーのメールアドレス。
 * @param {string} password - ユーザーのパスワード。
 * @param {function} setError - エラーメッセージを設定する関数。
 * @returns {Promise<{token: string, message: string} | null>} - 成功時の認証トークン、またはエラー時はnull。
 */
export const loginUser = async (email, password, setError) => {
    try {
        // FastAPIの /user/login エンドポイントはOAuth2PasswordRequestFormを使用するため、
        // x-www-form-urlencoded 形式でデータを送信する必要がある (JSONではない)
        const body = new URLSearchParams({ 
            username: email, // FastAPIはemailを 'username'として受け取る
            password: password 
        });

        const response = await fetch(`${API_BASE_URL}/user/login`, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/x-www-form-urlencoded' 
            },
            body: body
        });
        
        const data = await response.json();

        if (!response.ok) {
            // バックエンド (routers/users.py) のエラーメッセージをそのまま表示
            const detail = data.detail || "認証に失敗しました。";
            throw new Error(detail);
        }

        // FastAPIの応答: Tokenモデルのフィールド (access_token, message)
        return { 
            token: data.access_token, 
            message: data.message 
        };
    } catch (e) {
        console.error("Login Error:", e);
        setError(`ログインエラー: ${e.message}`);
        return null;
    }
};