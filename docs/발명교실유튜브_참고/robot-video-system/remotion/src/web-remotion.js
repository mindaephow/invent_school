// build_web.mjs 가 화면용으로 묶을 때 remotion 대신 쓰는 것: 시간이 1초에 멈춰 있다
export { interpolate } from "../node_modules/remotion/dist/esm/no-react.mjs";
export const useCurrentFrame = () => 30, useVideoConfig = () => ({ fps: 30 }), staticFile = (f) => f, spring = () => 1;
const None = () => null;
export { None as AbsoluteFill, None as Img, None as Audio, None as Sequence };
