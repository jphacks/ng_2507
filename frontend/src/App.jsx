import { useState } from 'react'
import './App.css'

export default function App() {
  const [message, setMessage] = useState('');

  const handleSend = async () => {
    if (!message.trim()) return; // 空メッセージは送信しない

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message }),
      });

      if (response.ok) {
        const data = await response.json();
        console.log('送信成功:', data);
        setMessage(''); // 送信後、入力欄をクリア
      }
    } catch (error) {
      console.error('送信エラー:', error);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSend();
    }
  };

  return (
    <div className="Main" style={{ display: "flex", flexDirection: "row", justifyContent: "space-between" }}>
      {/* Left section - Light blue area */}
    <div className="ChatBox">
      <input
        type="text"
        placeholder="メッセージを書く"
        className="TextBox"
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        onKeyPress={handleKeyPress}
      />
      <button className="SendButton" onClick={handleSend}>
        送信
      </button>
    </div>

        {/* Emergency notification button */}
        <div style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", height: "100%" }}>
        <div>
          <button className="EMGButton">
            <span className="text-[#000000] text-5xl font-normal leading-tight">
              緊急
              <br />
              通知
            </span>
          </button>
        </div>

        {/* Labor pains button */}
        <div>
          <button className="PainButton">
            <span className="text-[#000000] text-5xl font-normal">陣痛</span>
          </button>
        </div>
      </div>
    </div>
  )
 }
