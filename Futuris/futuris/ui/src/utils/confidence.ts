import type { ConfidenceLevel } from '../api/types';

export function confidenceExplanation(confidence: ConfidenceLevel): string {
  return `The ${confidence} label is a qualitative assessment for this forecast, not a measured calibration score or a guarantee of accuracy.`;
}
