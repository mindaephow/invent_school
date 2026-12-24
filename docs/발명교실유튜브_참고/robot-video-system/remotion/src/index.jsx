import React from "react";
import { registerRoot, Composition } from "remotion";
import { Scene1, FPS } from "./Scene1.jsx";
import { Compare } from "./Compare.jsx";
import { RigTest } from "./RigTest.jsx";
import { CharStill, CastShow } from "./Cast.jsx";
import { Sheet } from "./Sheet.jsx";
import { Opening, Title, OPENING_SEC } from "./Opening.jsx";

registerRoot(() => (
  <>
    <Composition id="ep00-s1" component={Scene1} durationInFrames={30 * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="opening" component={Opening} durationInFrames={OPENING_SEC * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="title" component={Title} durationInFrames={192} fps={FPS} width={1920} height={1080} />
    <Composition id="compare" component={Compare} durationInFrames={5 * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="rig-test" component={RigTest} durationInFrames={7 * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="char" component={CharStill} durationInFrames={1} fps={FPS} width={800} height={1000} defaultProps={{ name: "pooh" }} />
    <Composition id="cast-show" component={CastShow} durationInFrames={6 * FPS} fps={FPS} width={2400} height={2240} />
    <Composition id="sheet" component={Sheet} durationInFrames={1} fps={FPS} width={2000} height={1125} defaultProps={{ name: "zoomy" }} />
  </>
));
