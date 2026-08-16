import { useEffect, useState } from "react";

type HealthResponse = {
  status: string;
};

function App() {
  const [message, setMessage] = useState("连接后端中");

  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await fetch("http://127.0.0.1:8000/health");

        if (!response.ok) {
          throw new Error(`请求失败：${response.status}`);
        }

        const data = (await response.json()) as HealthResponse;

        if (data.status === "ok") {
          setMessage("后端连接成功");
        } else {
          setMessage("后端连接异常");
        }
      } catch (error) {
        console.log(error);
        setMessage("后端连接失败");
      }
    }

    checkBackend();
  }, []);

  return (
    <main>
      <h1>ChangePilot AI</h1>
      <p>{message}</p>
    </main>
  );
}

export default App;
