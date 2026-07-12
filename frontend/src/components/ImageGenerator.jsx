import React, { useEffect, useState } from "react";
import PromptInput from "./PromptInput";
import ImageGallery from "./ImageGallery";
import { generateImage, fetchGallery, deleteImage, imageUrl } from "../api/client";

export default function ImageGenerator() {
  const [images, setImages] = useState([]);
  const [latestImage, setLatestImage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadGallery();
  }, []);

  async function loadGallery() {
    try {
      const data = await fetchGallery();
      setImages(data.images);
    } catch (e) {
      console.error("Failed to load gallery", e);
    }
  }

  async function handleGenerate(params) {
    setIsLoading(true);
    setError(null);
    try {
      const result = await generateImage(params);
      setLatestImage(result);
      setImages((prev) => [result, ...prev]);
    } catch (e) {
      setError(e.message);
    } finally {
      setIsLoading(false);
    }
  }

  async function handleDelete(imageId) {
    try {
      await deleteImage(imageId);
      setImages((prev) => prev.filter((img) => img.id !== imageId));
      if (latestImage?.id === imageId) setLatestImage(null);
    } catch (e) {
      console.error("Failed to delete image", e);
    }
  }

  return (
    <div className="image-generator">
      <PromptInput onGenerate={handleGenerate} isLoading={isLoading} />

      {error && <div className="error-banner">{error}</div>}

      {isLoading && (
        <div className="loading-indicator">
          Generating your image — this can take 10-30s (longer if the model is cold-starting)...
        </div>
      )}

      {latestImage && !isLoading && (
        <div className="latest-result">
          <h3>Latest generation</h3>
          <img src={imageUrl(latestImage.image_url)} alt={latestImage.prompt} />
          <p>{latestImage.prompt}</p>
        </div>
      )}

      <h3>Gallery</h3>
      <ImageGallery images={images} onDelete={handleDelete} />
    </div>
  );
}
