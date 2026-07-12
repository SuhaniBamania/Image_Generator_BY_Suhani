import React, { useEffect, useState } from "react";
import { fetchStyles } from "../api/client";

export default function PromptInput({ onGenerate, isLoading }) {
  const [prompt, setPrompt] = useState("");
  const [negativePrompt, setNegativePrompt] = useState("");
  const [style, setStyle] = useState("none");
  const [styles, setStyles] = useState(["none"]);
  const [steps, setSteps] = useState(30);
  const [guidanceScale, setGuidanceScale] = useState(7.5);
  const [seed, setSeed] = useState("");
  const [showAdvanced, setShowAdvanced] = useState(false);

  useEffect(() => {
    fetchStyles()
      .then((data) => setStyles(data.styles))
      .catch(() => setStyles(["none"]));
  }, []);

  function handleSubmit(e) {
    e.preventDefault();
    if (!prompt.trim()) return;

    onGenerate({
      prompt: prompt.trim(),
      style,
      negative_prompt: negativePrompt.trim(),
      num_inference_steps: steps,
      guidance_scale: guidanceScale,
      seed: seed === "" ? null : Number(seed),
      postprocess: { sharpen: true, contrast: true },
    });
  }

  return (
    <form className="prompt-input" onSubmit={handleSubmit}>
      <textarea
        placeholder="Describe the image you want to generate..."
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        rows={3}
        maxLength={500}
      />

      <div className="prompt-row">
        <label>
          Style
          <select value={style} onChange={(e) => setStyle(e.target.value)}>
            {styles.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </label>

        <button
          type="button"
          className="link-button"
          onClick={() => setShowAdvanced((v) => !v)}
        >
          {showAdvanced ? "Hide" : "Show"} advanced options
        </button>
      </div>

      {showAdvanced && (
        <div className="advanced-options">
          <label>
            Negative prompt
            <input
              type="text"
              value={negativePrompt}
              onChange={(e) => setNegativePrompt(e.target.value)}
              placeholder="things to avoid, e.g. blurry, low quality"
            />
          </label>

          <label>
            Steps: {steps}
            <input
              type="range"
              min="10"
              max="75"
              value={steps}
              onChange={(e) => setSteps(Number(e.target.value))}
            />
          </label>

          <label>
            Guidance scale: {guidanceScale}
            <input
              type="range"
              min="1"
              max="20"
              step="0.5"
              value={guidanceScale}
              onChange={(e) => setGuidanceScale(Number(e.target.value))}
            />
          </label>

          <label>
            Seed (optional)
            <input
              type="number"
              value={seed}
              onChange={(e) => setSeed(e.target.value)}
              placeholder="random"
            />
          </label>
        </div>
      )}

      <button type="submit" className="generate-button" disabled={isLoading}>
        {isLoading ? "Generating..." : "Generate Image"}
      </button>
    </form>
  );
}
