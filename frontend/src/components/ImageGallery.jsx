import React from "react";
import { imageUrl } from "../api/client";

export default function ImageGallery({ images, onDelete }) {
  if (!images || images.length === 0) {
    return <p className="gallery-empty">No images yet — generate your first one above.</p>;
  }

  return (
    <div className="image-gallery">
      {images.map((img) => (
        <div className="gallery-card" key={img.id}>
          <img src={imageUrl(img.image_url)} alt={img.prompt} loading="lazy" />
          <div className="gallery-card-body">
            <p className="gallery-prompt" title={img.prompt}>
              {img.prompt}
            </p>
            <p className="gallery-meta">
              steps: {img.params?.num_inference_steps} · guidance:{" "}
              {img.params?.guidance_scale}
              {img.params?.seed !== null && img.params?.seed !== undefined
                ? ` · seed: ${img.params.seed}`
                : ""}
            </p>
            {onDelete && (
              <button className="delete-button" onClick={() => onDelete(img.id)}>
                Delete
              </button>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
