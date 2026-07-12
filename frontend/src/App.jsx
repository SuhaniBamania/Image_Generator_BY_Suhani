import React from "react";
import ImageGenerator from "./components/ImageGenerator";
import "./styles/App.css";

export default function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>AI Image Generator</h1>
        <p>Text-to-image using the Stable Diffusion Hugging Face API</p>
      </header>
      <main>
        <ImageGenerator />
      </main>
      <footer className="app-footer">
        <p>Powered by Hugging Face Inference API · Stable Diffusion</p>
      </footer>
    </div>
  );
}
