"use client";

import { useState } from "react";
import { fmtNumber } from "@/lib/utils/format";

interface Props {
  betaHat: number; // primary β̂ for the example domain
  defaultCalibration?: number;
}

const MIN = 0.1;
const MAX = 10.0;
const STEP = 0.1;

function denominator(c: number) {
  return -0.5 * (1.0 + 1.0 / c);
}

export function CalibrationSlider({ betaHat, defaultCalibration = 1.0 }: Props) {
  const [c, setC] = useState(defaultCalibration);
  const epsilonHat = betaHat / denominator(c);
  const epsilonAtDefault = betaHat / denominator(defaultCalibration);

  return (
    <div className="card p-5">
      <label htmlFor="calibration" className="eyebrow block">
        Prior precision σ⁻² + λ_I·e
      </label>
      <input
        id="calibration"
        type="range"
        min={MIN}
        max={MAX}
        step={STEP}
        value={c}
        onChange={(e) => setC(Number(e.target.value))}
        className="mt-3 w-full accent-ink"
        aria-valuemin={MIN}
        aria-valuemax={MAX}
        aria-valuenow={c}
        aria-label="Prior precision calibration"
      />
      <div className="mt-3 grid grid-cols-2 gap-4 text-caption">
        <div>
          <p className="eyebrow">Calibration</p>
          <p className="mt-1 font-mono tnum text-h3">{fmtNumber(c, 2)}</p>
        </div>
        <div>
          <p className="eyebrow">Implied ε̂</p>
          <p className="mt-1 font-mono tnum text-h3">{fmtNumber(epsilonHat)}</p>
        </div>
      </div>
      <p className="mt-3 text-caption text-mute">
        Under your chosen calibration σ⁻² + λ_I·e = {fmtNumber(c, 2)}, ε̂ for this
        example domain is {fmtNumber(epsilonHat)}. Under the pre-registered default
        of 1.0, it is {fmtNumber(epsilonAtDefault)}. The structural denominator is
        ∂log(MB)/∂κ = −½ · (1 + 1/(σ⁻² + λ_I·e)).
      </p>
    </div>
  );
}
