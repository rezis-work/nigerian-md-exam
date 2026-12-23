import { ImageResponse } from "next/og";

export const size = {
  width: 180,
  height: 180,
};
export const contentType = "image/png";

export default function AppleIcon() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: "linear-gradient(135deg, #047857 0%, #0f766e 100%)",
          borderRadius: 40,
          position: "relative",
        }}
      >
        {/* Vertical bar of medical cross */}
        <div
          style={{
            position: "absolute",
            width: 34,
            height: 104,
            borderRadius: 10,
            background: "#ffffff",
          }}
        />
        {/* Horizontal bar of medical cross */}
        <div
          style={{
            position: "absolute",
            width: 104,
            height: 34,
            borderRadius: 10,
            background: "#ffffff",
          }}
        />
        {/* Center dot */}
        <div
          style={{
            position: "absolute",
            width: 18,
            height: 18,
            borderRadius: 999,
            background: "#047857",
          }}
        />
        {/* Top-right gold excellence dot */}
        <div
          style={{
            position: "absolute",
            top: 24,
            right: 24,
            width: 22,
            height: 22,
            borderRadius: 999,
            background: "#f59e0b",
          }}
        />
      </div>
    ),
    { ...size }
  );
}
