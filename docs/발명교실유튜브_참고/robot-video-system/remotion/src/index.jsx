import React from "react";
import { registerRoot, Composition } from "remotion";
import { Scene1, FPS } from "./Scene1.jsx";
import { Compare } from "./Compare.jsx";
import { RigTest } from "./RigTest.jsx";
import { CharStill, CastShow, DiagShow } from "./Cast.jsx";
import { Sheet } from "./Sheet.jsx";
import { Opening, Title, OPENING_SEC } from "./Opening.jsx";
import { Opening2, OPENING2_SEC } from "./Opening2.jsx";
import { CastMove, CAST_MOVE_SEC } from "./Moves.jsx";
import { ActShow } from "./Acts.jsx";
import { Episode } from "./Episode.jsx";
import { Board01, boardHeight, Picture } from "./Board01.jsx";

registerRoot(() => (
  <>
    <Composition id="ep00-s1" component={Scene1} durationInFrames={30 * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="opening" component={Opening} durationInFrames={OPENING_SEC * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="opening2" component={Opening2} durationInFrames={OPENING2_SEC * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="title" component={Title} durationInFrames={192} fps={FPS} width={1920} height={1080} />
    <Composition id="compare" component={Compare} durationInFrames={5 * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="rig-test" component={RigTest} durationInFrames={7 * FPS} fps={FPS} width={1920} height={1080} />
    <Composition id="char" component={CharStill} durationInFrames={1} fps={FPS} width={800} height={1000} defaultProps={{ name: "pooh" }} />
    <Composition id="cast-show" component={CastShow} durationInFrames={6 * FPS} fps={FPS} width={2400} height={2240} />
    <Composition id="cast-diag" component={DiagShow} durationInFrames={90} fps={FPS} width={1960} height={1500} defaultProps={{ from: 0, names: null, sit: false, side: "front" }} />
    <Composition id="cast-move" component={CastMove} durationInFrames={Math.round(CAST_MOVE_SEC * FPS)} fps={FPS} width={1920} height={1080} />
    <Composition id="act-show" component={ActShow} durationInFrames={6 * FPS} fps={FPS} width={1920} height={1920} defaultProps={{ name: "zoomy" }} />
    <Composition id="board01" component={Board01} durationInFrames={90} fps={FPS} width={980} height={1144} defaultProps={{ no: 1 }} calculateMetadata={({ props }) => ({ height: boardHeight(props.no) })} />
    <Composition id="bg" component={Picture} durationInFrames={1} fps={FPS} width={1920} height={1080} defaultProps={{ c: { cast: [] } }} />
    <Composition id="episode" component={Episode} durationInFrames={FPS} fps={FPS} width={1920} height={1080} defaultProps={{ ep: 1, from: 0, dur: 1, scenes: [], table: [] }} calculateMetadata={({ props }) => ({ durationInFrames: Math.round(props.dur * FPS) })} />
    <Composition id="letters" component={({ html }) => <div dangerouslySetInnerHTML={{ __html: html }} />} durationInFrames={1} fps={FPS} width={1920} height={5400} defaultProps={{ html: "" }} />
    <Composition id="sheet" component={Sheet} durationInFrames={1} fps={FPS} width={2000} height={1125} defaultProps={{ name: "zoomy" }} />
  </>
));
