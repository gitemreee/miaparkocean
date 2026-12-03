import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { SectionHeading } from "@/components/ui/SectionHeading";
import { Reveal } from "@/components/ui/Reveal";
import { shortFilm } from "@/data/media";
import { GallerySlider } from "./GallerySlider";
import { ShortFilm } from "./ShortFilm";

export function GalleryPreview() {
  return (
    <section id="galeri" className="surface-paper py-12 md:py-24">
      <div className="container-luxe">
        <SectionHeading
          eyebrow="Galeri"
          title={<>Projeyi <span className="gilded">yakından keşfedin</span></>}
          lead="Dış mekân, sosyal alanlar ve iç mekân tasarımlarından seçkiler."
        />
      </div>

      {/* Kayar galeri — tam genişlik */}
      <Reveal className="mt-12">
        <GallerySlider />
      </Reveal>

      {/* Kısa film — dikey (9:16) kart + kısa açıklama */}
      <div className="container-luxe">
        <div className="mx-auto mt-14 grid max-w-5xl items-center gap-10 md:mt-20 md:grid-cols-[minmax(0,340px)_1fr] md:gap-16">
          <Reveal>
            <div className="mx-auto w-full max-w-[300px] md:max-w-[340px]">
              <ShortFilm />
            </div>
          </Reveal>
          <Reveal delay={0.1}>
            <div className="text-center md:text-left">
              <div className="flex items-center justify-center gap-3 md:justify-start">
                <span className="h-[3px] w-7 rounded-full bg-gradient-surf" aria-hidden="true" />
                <span className="eyebrow text-accent">Kısa Film</span>
              </div>
              <h3 className="mt-4 text-balance text-[1.5rem] leading-[1.15] text-ink sm:text-[1.9rem] md:text-[2.4rem]">
                MİA PARK OCEAN&apos;ı <span className="gilded">1 dakikada</span> izleyin
              </h3>
              <p className="mt-4 text-pretty text-[0.95rem] leading-relaxed text-ink/60 md:text-lg">{shortFilm.caption}</p>
            </div>
          </Reveal>
        </div>
      </div>

      <div className="container-luxe">
        <Reveal delay={0.1}>
          <div className="mt-10 text-center">
            <Link href="/galeri" className="inline-flex items-center gap-2 rounded-full bg-accent px-8 py-4 text-sm font-semibold text-white transition-colors hover:bg-accent-600">
              Tüm Galeriyi Gör <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
