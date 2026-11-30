"use client";

import { useRef, useState } from "react";
import { Play } from "lucide-react";
import { shortFilm } from "@/data/media";

// Dikey (9:16) kısa film kartı. Oynat'a basılmadan filmden tek bayt inmez
// (preload="none"); yalnızca küçük kapak görseli yüklenir. Oynatma tıklamanın
// içinde başlatılır ki iOS sesli oynatmayı engellemesin.
export function ShortFilm() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [started, setStarted] = useState(false);

  const start = () => {
    const v = videoRef.current;
    if (!v) return;
    setStarted(true);
    v.play().catch(() => setStarted(false));
  };

  return (
    <div className="relative aspect-[9/16] w-full overflow-hidden rounded-3xl bg-ink shadow-[0_30px_70px_-25px_rgba(4,40,58,0.55)] ring-1 ring-ink/10">
      <video
        ref={videoRef}
        src={shortFilm.file}
        poster={shortFilm.poster}
        preload="none"
        playsInline
        controls={started}
        title={shortFilm.title}
        className="h-full w-full object-cover"
      />
      {!started && (
        <button
          type="button"
          onClick={start}
          aria-label={`${shortFilm.title}: sesli izle (${shortFilm.duration})`}
          className="group absolute inset-0 flex items-center justify-center rounded-3xl focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-inset focus-visible:ring-accent-300"
        >
          <span className="absolute inset-0 bg-gradient-to-t from-ink/55 via-transparent to-transparent" aria-hidden="true" />
          <span className="relative flex h-20 w-20 items-center justify-center rounded-full bg-white/90 text-accent shadow-xl ring-8 ring-white/25 backdrop-blur-sm transition-transform duration-300 group-hover:scale-110 group-focus-visible:scale-110">
            <Play className="ml-1 h-8 w-8 fill-current" aria-hidden="true" />
          </span>
          <span className="absolute bottom-4 left-4 rounded-full bg-ink/60 px-3 py-1 text-xs font-semibold tracking-wide text-white backdrop-blur-sm">
            {shortFilm.duration}
          </span>
        </button>
      )}
    </div>
  );
}
