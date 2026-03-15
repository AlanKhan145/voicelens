import { useEffect, useRef } from "react";

interface WaveformVisualizerProps {
  audioContext: AudioContext | null;
  stream: MediaStream | null;
}

export function WaveformVisualizer({ audioContext, stream }: WaveformVisualizerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>();
  const analyserRef = useRef<AnalyserNode>();

  useEffect(() => {
    if (!audioContext || !stream) return;

    const analyser = audioContext.createAnalyser();
    analyser.fftSize = 256;
    analyser.smoothingTimeConstant = 0.8;
    analyserRef.current = analyser;

    const source = audioContext.createMediaStreamSource(stream);
    source.connect(analyser);

    const draw = () => {
      const canvas = canvasRef.current;
      if (!canvas) return;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      const { width, height } = canvas;

      const bufferLength = analyser.frequencyBinCount;
      const dataArray = new Uint8Array(bufferLength);
      analyser.getByteFrequencyData(dataArray);

      ctx.clearRect(0, 0, width, height);

      const gradient = ctx.createLinearGradient(0, 0, 0, height);
      gradient.addColorStop(0, "#3B82F6");
      gradient.addColorStop(1, "#1E3A8A");
      ctx.fillStyle = gradient;

      const barWidth = (width / bufferLength) * 2.5;
      let x = 0;
      dataArray.forEach((value) => {
        const barHeight = (value / 255) * height;
        ctx.fillRect(x, height - barHeight, barWidth, barHeight);
        x += barWidth + 1;
      });

      animationRef.current = requestAnimationFrame(draw);
    };

    draw();
    return () => {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
      analyser.disconnect();
    };
  }, [audioContext, stream]);

  return (
    <canvas
      ref={canvasRef}
      width={800}
      height={80}
      className="h-20 w-full rounded-lg bg-gray-900"
    />
  );
}
