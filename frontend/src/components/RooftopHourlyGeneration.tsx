import { useEffect, useState } from 'react'

type Hour = { interval_end_utc: string; generation_kwh: number | null }
type Forecast = {
  mode: 'live_forecast' | 'historical_forecast_replay'
  balance: { rows: Hour[] }
}

const intervalTime = new Intl.DateTimeFormat('en-IN', {
  timeZone: 'Asia/Kolkata', day: 'numeric', month: 'short', year: 'numeric',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
})

export default function RooftopHourlyGeneration({ capacity, ratio }: { capacity: number; ratio: number }) {
  const [attempt, setAttempt] = useState(0)
  const [forecast, setForecast] = useState<Forecast | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    if (!attempt) return
    const controller = new AbortController()
    const query = new URLSearchParams({ capacity_kwp: String(capacity), performance_ratio: String(ratio) })
    async function load() {
      try {
        const response = await fetch('/api/v1/energy/scenario?' + query, { signal: controller.signal })
        if (!response.ok) throw new Error()
        const data: Forecast = await response.json()
        if (!['live_forecast', 'historical_forecast_replay'].includes(data.mode) ||
          !Array.isArray(data.balance?.rows) || !data.balance.rows.length ||
          !data.balance.rows.every(row => Number.isFinite(Date.parse(row.interval_end_utc)) &&
            (row.generation_kwh === null || Number.isFinite(row.generation_kwh)))) throw new Error()
        if (!controller.signal.aborted) setForecast(data)
      } catch {
        if (!controller.signal.aborted) setFailed(true)
      }
    }
    void load()
    return () => controller.abort()
  }, [attempt, capacity, ratio])

  if (capacity < 0.1 || capacity > 10000) return <p>Hourly forecasts support capacities from 0.1 to 10,000 kWp.</p>
  if (!forecast) return <>
    <button type="button" disabled={attempt > 0 && !failed} onClick={() => {
      setFailed(false)
      setAttempt(value => value + 1)
    }}>{failed ? 'Retry hourly forecast' : 'Load hourly solar forecast'}</button>
    {attempt > 0 && <p role="status">{failed ? 'Hourly forecast unavailable.' : 'Loading regional solar forecast…'}</p>}
  </>

  const peak = Math.max(0.01, ...forecast.balance.rows.map(row => row.generation_kwh ?? 0))
  return <section aria-label="Hourly solar generation">
    <h5>{forecast.mode === 'live_forecast' ? 'Live regional forecast' : 'Historical regional forecast replay'}</h5>
    <p>Estimated generation uses regional solar radiation, roof capacity and performance ratio. Times mark the end of each hour in IST.</p>
    <table><thead><tr><th>Interval end</th><th>Generation (kWh)</th></tr></thead>
      <tbody>{forecast.balance.rows.map(row => <tr key={row.interval_end_utc}>
        <td>{intervalTime.format(new Date(row.interval_end_utc))}</td>
        <td>{row.generation_kwh === null ? 'Unavailable' : <>
          <meter aria-hidden="true" min={0} max={peak} value={row.generation_kwh} /> {row.generation_kwh.toFixed(2)}
        </>}</td>
      </tr>)}</tbody>
    </table>
  </section>
}
