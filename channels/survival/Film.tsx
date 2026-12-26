import {
  AbsoluteFill,
  cancelRender,
  Audio,
  Composition,
  Img,
  Sequence,
  interpolate,
  registerRoot,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Survivor } from "./Survivor";
import { CharacterHead, type Expression } from "./Expressions";
import data from "./episode.json";

type Shot = {
  id: string;
  start: number;
  frames: number;
  plate: string;
  zoom: number[];
  action?: string;
  initial?: Expression;
  emotion?: Expression;
  change?: number;
  x?: number;
  feet?: number;
  scale?: number;
};

// Proposal samples can load episode.json directly, outside the Python renderer.
function checkActing(s: Shot) {
  if (s.zoom.length !== 2 || s.zoom.some(z => !Number.isFinite(z) || z < 1 || z > 2)) {
    throw new Error(s.id + ": use 1–2x zoom and a dedicated illustration for tighter views");
  }
  if (s.action !== "react" && s.action !== "wake") return;
  if (s.action === "react" && (!s.initial || !s.emotion || s.initial === s.emotion)) {
    throw new Error(s.id + ": choose distinct initial and final expressions");
  }
  const transition = s.action === "wake" ? 16 : 9;
  const hold = Math.ceil(data.fps / 2);
  const start = Math.floor(s.frames * (s.change ?? 0.45));
  if (!Number.isFinite(start) || start < 0 || s.frames - start < transition + hold) {
    throw new Error(s.id + ": move the change earlier or extend the shot for a half-second hold");
  }
}

(data.shots as Shot[]).forEach(checkActing);

function Scene({ shot: s }: { shot: Shot }) {
  const f = useCurrentFrame();
  const p = f / Math.max(1, s.frames - 1);
  const camera = interpolate(p, [0, 1], s.zoom);
  const change = Math.floor(s.frames * (s.change ?? 0.45));
  const waking = s.action === "wake";
  const wake = waking ? Math.min(1, Math.max(0, (f - change) / 16)) : 0;
  const walk = s.action === "walk";
  const reacting = s.action === "react";
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#192538" }}>
      <AbsoluteFill style={{ transform: "scale(" + camera + ")" }}>
        <Img
          src={staticFile(s.plate)}
          onLoad={({ currentTarget: img }) => {
            const peak = Math.max(...s.zoom);
            if (peak > 1.15 && (img.naturalWidth < data.width * peak - 1e-7 ||
                img.naturalHeight < data.height * peak - 1e-7)) {
              cancelRender(new Error(s.id + ": insufficient background detail for this zoom"));
            }
          }}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
        {s.action && (
          <svg
            viewBox="0 0 1920 1080"
            style={{ position: "absolute", width: "100%", height: "100%" }}
          >
            <g transform={`translate(${s.x} ${s.feet}) scale(${s.scale})`}>
              {waking || s.action === "sleep" ? (
                <g
                  transform={`translate(0 ${-63 - 66 * wake + 2 * Math.sin(f / 12)}) rotate(${-65 + 64 * wake})`}
                >
                  <path
                    d="M0 50 V125 M-35 112 L0 65 L35 112"
                    stroke="#171824"
                    strokeWidth={5}
                    fill="none"
                  />
                  <CharacterHead
                    from="asleep"
                    expression={s.emotion ?? "tired"}
                    progress={wake}
                  />
                </g>
              ) : (
                <g transform="translate(0 -462)">
                  <Survivor
                    frame={f}
                    startX={0}
                    startFrame={walk ? 0 : s.frames + 1}
                    framesPerStep={Math.max(1, (s.frames - 1) / 6)}
                    expression={reacting ? s.initial : s.emotion}
                    reaction={s.emotion}
                    reactionFrame={reacting ? change : s.frames + 1}
                    headTiltFrame={change}
                    blinkFrames={[18, 21, 24, 91, 94, 97]}
                  />
                </g>
              )}
            </g>
          </svg>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
}

const Film = () => (
  <AbsoluteFill>
    {(data.shots as Shot[]).map((s) => (
      <Sequence key={s.id} from={s.start} durationInFrames={s.frames}>
        <Scene shot={s} />
      </Sequence>
    ))}
    {data.audio && <Audio src={staticFile(data.audio)} />}
  </AbsoluteFill>
);
registerRoot(() => (
  <Composition
    id="Survival"
    component={Film}
    width={data.width}
    height={data.height}
    fps={data.fps}
    durationInFrames={data.frames}
  />
));
