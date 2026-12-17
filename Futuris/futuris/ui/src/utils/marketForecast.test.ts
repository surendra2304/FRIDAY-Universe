import { describe, expect, it } from 'vitest';

import type { MarketForecastResponse } from '../api/types';
import { formatMarketForecastSummary } from './marketForecast';

describe('market forecast dashboard summary', () => {
  it('uses the API target, horizon, unit, and measured provenance verbatim', () => {
    const forecast: MarketForecastResponse = {
      status: 'OK',
      symbol: 'BTCUSDT',
      target: 'market:crypto:BTCUSDT:volatility_24h',
      horizon_hours: 24,
      unit: 'annualized_volatility_fraction',
      observation_provenance: {
        status: 'measured',
        source: 'market_data:fixture:BTC-USD',
        provider: 'fixture',
        observed_at: '2026-12-11T17:30:00+00:00',
        sample_size: 200,
        interval: '1h',
        unit: 'USD',
      },
      volatility_forecast: {
        probability: 0.42,
        confidence: 0,
        horizon_hours: 24,
        range_pct: [-2.5, 3.5],
        expected_volatility: 0.6,
        drivers: [],
      },
      regime_outlook: {
        current: 'RANGING',
        predicted_direction: 'SIDEWAYS',
      },
      intelx_context_included: false,
      forecast_id: 'fixture-forecast',
      timestamp: '2026-12-11T17:30:00+00:00',
    };

    const summary = formatMarketForecastSummary(forecast);

    expect(summary).toContain(forecast.target);
    expect(summary).toContain('horizon 24h');
    expect(summary).toContain('unit annualized_volatility_fraction');
    expect(summary).toContain('observed 2026-12-11T17:30:00+00:00');
    expect(summary).toContain('source market_data:fixture:BTC-USD');
    expect(summary).not.toContain('dispatch');
  });
});
