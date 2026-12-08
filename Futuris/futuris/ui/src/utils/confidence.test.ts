import { describe, expect, it } from 'vitest';
import { confidenceExplanation } from './confidence';

describe('confidenceExplanation', () => {
  it.each(['high', 'medium', 'low'] as const)(
    'describes %s confidence without implying measured reliability',
    (confidence) => {
      const explanation = confidenceExplanation(confidence);
      expect(explanation).toContain(`The ${confidence} label is a qualitative assessment`);
      expect(explanation).toContain('not a measured calibration score');
      expect(explanation).toContain('or a guarantee of accuracy');
    },
  );
});
