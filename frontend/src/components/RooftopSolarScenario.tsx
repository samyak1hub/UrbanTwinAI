import RooftopHourlyGeneration from './RooftopHourlyGeneration'
import { useState } from 'react'

const defaults = {
  usableRoofPercent: 50,
  panelDensity: 200,
  peakSunHours: 5,
  performancePercent: 80,
}

export default function RooftopSolarScenario({ footprintArea }: { footprintArea: number }) {
  const [assumptions, setAssumptions] = useState(defaults)
  const usableArea = footprintArea * assumptions.usableRoofPercent / 100
  const capacity = usableArea * assumptions.panelDensity / 1000
  const dailyGeneration = capacity * assumptions.peakSunHours * assumptions.performancePercent / 100

  return (
    <section aria-label="Illustrative rooftop solar potential">
      <h4>Rooftop solar scenario</h4>
      <fieldset className="rooftop-solar-controls">
        <legend>Scenario assumptions</legend>
        <label>
          Usable roof area ({assumptions.usableRoofPercent}%)
          <input type="range" min="0" max="100" step="1" value={assumptions.usableRoofPercent}
            onChange={event => setAssumptions({ ...assumptions, usableRoofPercent: event.currentTarget.valueAsNumber })} />
        </label>
        <label>
          Panel power density ({assumptions.panelDensity} Wp/m²)
          <input type="range" min="100" max="300" step="5" value={assumptions.panelDensity}
            onChange={event => setAssumptions({ ...assumptions, panelDensity: event.currentTarget.valueAsNumber })} />
        </label>
        <label>
          Peak-sun hours ({assumptions.peakSunHours} h/day)
          <input type="range" min="0" max="10" step="0.25" value={assumptions.peakSunHours}
            onChange={event => setAssumptions({ ...assumptions, peakSunHours: event.currentTarget.valueAsNumber })} />
        </label>
        <label>
          Performance ratio ({assumptions.performancePercent}%)
          <input type="range" min="10" max="100" step="1" value={assumptions.performancePercent}
            onChange={event => setAssumptions({ ...assumptions, performancePercent: event.currentTarget.valueAsNumber })} />
        </label>
        <button type="button" onClick={() => setAssumptions(defaults)}>Reset assumptions</button>
      </fieldset>
      <dl>
        <dt>Assumed usable roof area</dt>
        <dd>{usableArea.toFixed(1)} m²</dd>
        <dt>Illustrative installed capacity</dt>
        <dd>{capacity.toFixed(2)} kWp</dd>
        <dt>Illustrative daily generation</dt>
        <dd>{dailyGeneration.toFixed(1)} kWh/day</dd>
      </dl>
      <p>The scenario uses the building footprint as horizontal roof area and the peak-sun hours you select. Roof slope, shading, structural suitability and local restrictions are outside this estimate.</p>
      <RooftopHourlyGeneration key={capacity + "/" + assumptions.performancePercent}
        capacity={capacity} ratio={assumptions.performancePercent / 100} />
    </section>
  )
}
