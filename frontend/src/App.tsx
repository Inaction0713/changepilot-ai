import { useState } from "react";
import "./App.css";

function App() {
  const [beforeDocument, setBeforeDocument] = useState("");
  const [afterDocument, setAfterDocument] = useState("");
  const [result, setResult] = useState<unknown>(null);

  async function handleAnalyze() {
    const response = await fetch("/api/v1/analyses/preview", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        before_document: beforeDocument,
        after_document: afterDocument,
      }),
    });

    const data = await response.json();
    setResult(data);
    console.log(data);
  }

  return (
    <main>
      <h1>ChangePilot AI</h1>

      <label>
        修改前 PRD
        <textarea
          value={beforeDocument}
          onChange={(event) => setBeforeDocument(event.target.value)}
        />
      </label>

      <label>
        修改后 PRD
        <textarea
          value={afterDocument}
          onChange={(event) => setAfterDocument(event.target.value)}
        />
      </label>

      <button type="button" onClick={handleAnalyze}>
        分析变化
      </button>
      {/* pre 预格式化标签 保留换行、保留空格和缩进、默认使用等宽字体*/}
      {result && (
        /*
          result：需要转换的对象。
          null：不筛选、不修改对象中的字段。
          2：每一层使用两个空格缩进。
        */
        <pre>{JSON.stringify(result, null, 2)}</pre>
      )}
    </main>
  );
}

export default App;
