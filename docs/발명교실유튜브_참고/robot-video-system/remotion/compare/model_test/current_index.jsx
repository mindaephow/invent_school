import React from "react";
import { registerRoot, Composition } from "remotion";
import { Current } from "./current.jsx";

registerRoot(() => <Composition id="current" component={Current} durationInFrames={450} fps={30} width={960} height={540} />);
