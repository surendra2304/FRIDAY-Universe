import type { MarketForecastResponse } from '../api/types';

export function formatMarketForecastSummary(
  forecast: MarketForecastResponse,
): string {
  const provenance = forecast.observation_provenance;
  const observed = provenance.observed_at ?? 'not recorded';
  const source = provenance.source ?? provenance.provider ?? 'unavailable';

  return [
    `Forecast ${forecast.target}`,
    `horizon ${forecast.horizon_hours}h`,
    `unit ${forecast.unit}`,
    `volatility probability ${(forecast.volatility_forecast.probability * 100).toFixed(1)}%`,
    `observed ${observed}`,
    `source ${source}`,
    `samples ${provenance.sample_size}`,
  ].join(' | ');
}
