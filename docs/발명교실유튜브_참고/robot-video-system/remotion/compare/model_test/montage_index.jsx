import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {Montage} from './montage';

registerRoot(() => (
  <Composition id="montage" component={Montage} width={960} height={540} fps={30} durationInFrames={450} />
));
