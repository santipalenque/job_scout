import { useState, useMemo } from 'react'
import jobsRaw from './jobs_output.json'
import evalRaw from './jobs_evaluated.json'
import type { Job, JobsData, Evaluation, EvaluationsData } from './types'

const jobsData = jobsRaw as JobsData
const evalData = evalRaw as EvaluationsData

const evalByUrl = new Map<string, Evaluation>(
  evalData.evaluations.map(e => [e.url, e])
)

// ── helpers ───────────────────────────────────────────────────────────────────

const SOURCE_COLORS: Record<string, string> = {
  LinkedIn: 'bg-blue-100 text-blue-700',
  Remotive: 'bg-green-100 text-green-700',
  ZipRecruiter: 'bg-orange-100 text-orange-700',
  Dice: 'bg-red-100 text-red-700',
}
function sourceColor(s: string) {
  return SOURCE_COLORS[s] ?? 'bg-gray-100 text-gray-600'
}

const TECH_COLORS: Record<string, string> = {
  React: 'bg-cyan-100 text-cyan-800',
  TypeScript: 'bg-blue-100 text-blue-800',
  Python: 'bg-yellow-100 text-yellow-800',
  'Next.js': 'bg-gray-200 text-gray-800',
  Tailwind: 'bg-teal-100 text-teal-800',
  JavaScript: 'bg-yellow-50 text-yellow-700',
  WebSockets: 'bg-purple-100 text-purple-800',
  AI: 'bg-pink-100 text-pink-800',
}
function techColor(t: string) {
  return TECH_COLORS[t] ?? 'bg-gray-100 text-gray-600'
}

const VERDICT = {
  Apply:    { badge: 'bg-green-100 text-green-700',   ring: 'ring-green-300',  dot: 'bg-green-500',  label: 'Apply' },
  Consider: { badge: 'bg-yellow-100 text-yellow-700', ring: 'ring-yellow-300', dot: 'bg-yellow-400', label: 'Consider' },
  Discard:  { badge: 'bg-red-100 text-red-600',       ring: 'ring-red-300',    dot: 'bg-red-400',    label: 'Skip' },
}

function scoreColor(n: number) {
  if (n >= 8) return 'text-green-600'
  if (n >= 6) return 'text-yellow-600'
  return 'text-red-500'
}

// ── shared ui ─────────────────────────────────────────────────────────────────

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 flex flex-col gap-1">
      <span className="text-2xl font-bold text-gray-900">{value}</span>
      <span className="text-sm text-gray-500">{label}</span>
    </div>
  )
}

function ScorePill({ score, verdict }: { score: number; verdict: Evaluation['verdict'] }) {
  const v = VERDICT[verdict]
  return (
    <div className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full ring-1 ${v.badge} ${v.ring}`}>
      <span className={`text-sm font-bold ${scoreColor(score)}`}>{score}</span>
      <span className="text-xs text-gray-400">/10</span>
      <span className={`w-1.5 h-1.5 rounded-full ${v.dot}`} />
      <span className="text-xs font-medium">{v.label}</span>
    </div>
  )
}

function ViewButton({ url }: { url: string }) {
  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className="text-xs font-medium text-blue-600 hover:text-blue-800 hover:underline"
    >
      View listing →
    </a>
  )
}

// ── Jobs tab ──────────────────────────────────────────────────────────────────

function JobCard({ job }: { job: Job }) {
  const ev = evalByUrl.get(job.url)
  return (
    <div className={`bg-white rounded-xl border p-5 flex flex-col gap-3 hover:shadow-md transition-shadow ${
      ev ? VERDICT[ev.verdict].ring + ' ring-1' : 'border-gray-200'
    }`}>
      <div className="flex items-start justify-between gap-2">
        <div className="flex-1 min-w-0">
          <h2 className="font-semibold text-gray-900 text-base leading-tight">{job.title}</h2>
          <p className="text-sm text-gray-500 mt-0.5">{job.company}</p>
        </div>
        <div className="flex flex-col items-end gap-1.5 shrink-0">
          <span className={`text-xs font-medium px-2 py-1 rounded-full ${sourceColor(job.source)}`}>
            {job.source}
          </span>
          {ev && <ScorePill score={ev.score} verdict={ev.verdict} />}
        </div>
      </div>

      <p className="text-sm text-gray-600 leading-relaxed">{job.description}</p>

      <div className="flex flex-wrap gap-1.5">
        {job.technologies.map(t => (
          <span key={t} className={`text-xs font-medium px-2 py-0.5 rounded-full ${techColor(t)}`}>{t}</span>
        ))}
      </div>

      <div className="flex items-center justify-between mt-auto pt-2 border-t border-gray-100">
        <div className="flex items-center gap-3 text-xs text-gray-400">
          {job.remote && <span>🌐 Remote</span>}
          {job.salary !== 'Not specified' && (
            <span className="text-green-600 font-medium">{job.salary}</span>
          )}
          <span>{job.posted_date}</span>
        </div>
        <ViewButton url={job.url} />
      </div>
    </div>
  )
}

function JobsTab() {
  const [search, setSearch] = useState('')
  const [selectedSource, setSelectedSource] = useState('All')
  const [selectedTech, setSelectedTech] = useState('All')
  const [selectedVerdict, setSelectedVerdict] = useState('All')
  const [remoteOnly, setRemoteOnly] = useState(true)

  const sources = useMemo(() => ['All', ...Array.from(new Set(jobsData.jobs.map(j => j.source))).sort()], [])
  const techs = useMemo(() => ['All', ...Array.from(new Set(jobsData.jobs.flatMap(j => j.technologies))).sort()], [])

  const filtered = useMemo(() => {
    const q = search.toLowerCase()
    return jobsData.jobs.filter(job => {
      const ev = evalByUrl.get(job.url)
      return (
        (q === '' || job.title.toLowerCase().includes(q) || job.company.toLowerCase().includes(q)) &&
        (selectedSource === 'All' || job.source === selectedSource) &&
        (selectedTech === 'All' || job.technologies.includes(selectedTech)) &&
        (!remoteOnly || job.remote) &&
        (selectedVerdict === 'All' || (
          selectedVerdict === 'Apply'    && ev?.verdict === 'Apply' ||
          selectedVerdict === 'Consider' && ev?.verdict === 'Consider' ||
          selectedVerdict === 'Skip'     && ev?.verdict === 'Discard'
        ))
      )
    })
  }, [search, selectedSource, selectedTech, selectedVerdict, remoteOnly])

  return (
    <>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
        <StatCard label="Total listings" value={jobsData.total} />
        <StatCard label="With salary" value={jobsData.jobs.filter(j => j.salary !== 'Not specified').length} />
        <StatCard label="Sources" value={new Set(jobsData.jobs.map(j => j.source)).size} />
        <StatCard label="100% Remote" value={jobsData.jobs.filter(j => j.remote).length} />
      </div>

      <div className="flex flex-wrap gap-3 mb-4">
        <input type="text" placeholder="Search by title, company..."
          value={search} onChange={e => setSearch(e.target.value)}
          className="flex-1 min-w-48 px-4 py-2 rounded-lg border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <select value={selectedSource} onChange={e => setSelectedSource(e.target.value)}
          className="px-3 py-2 rounded-lg border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
          {sources.map(s => <option key={s}>{s}</option>)}
        </select>
        <select value={selectedTech} onChange={e => setSelectedTech(e.target.value)}
          className="px-3 py-2 rounded-lg border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
          {techs.map(t => <option key={t}>{t}</option>)}
        </select>
        <div className="flex rounded-lg border border-gray-200 bg-white overflow-hidden text-sm">
          {(['All', 'Apply', 'Consider', 'Skip'] as const).map(v => (
            <button key={v} onClick={() => setSelectedVerdict(v)}
              className={`px-3 py-2 transition-colors ${selectedVerdict === v ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-50'}`}>
              {v}
            </button>
          ))}
        </div>
        <button
          onClick={() => setRemoteOnly(r => !r)}
          className={`flex items-center gap-2 px-3 py-2 rounded-lg border text-sm font-medium transition-colors ${
            remoteOnly
              ? 'bg-blue-600 text-white border-blue-600'
              : 'bg-white text-gray-600 border-gray-200 hover:bg-gray-50'
          }`}
        >
          🌐 Remote only
        </button>
      </div>

      <p className="text-sm text-gray-400 mb-4">Showing {filtered.length} of {jobsData.total}</p>

      {filtered.length === 0
        ? <div className="text-center py-16 text-gray-400">No results for those filters.</div>
        : <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filtered.map((job, i) => <JobCard key={`${job.url}-${i}`} job={job} />)}
          </div>
      }
    </>
  )
}

// ── Evaluations tab ───────────────────────────────────────────────────────────

function EvalCard({ ev }: { ev: Evaluation }) {
  const v = VERDICT[ev.verdict]
  return (
    <div className={`bg-white rounded-xl border p-5 flex flex-col gap-3 hover:shadow-md transition-shadow ring-1 ${v.ring}`}>
      <div className="flex items-start gap-3">
        <div className={`shrink-0 w-14 h-14 rounded-full flex flex-col items-center justify-center ring-2 ${v.ring} bg-white`}>
          <span className={`text-xl font-bold leading-none ${scoreColor(ev.score)}`}>{ev.score}</span>
          <span className="text-xs text-gray-400">/10</span>
        </div>
        <div className="flex-1 min-w-0">
          <h2 className="font-semibold text-gray-900 text-base leading-tight">{ev.title}</h2>
          <p className="text-sm text-gray-500 mt-0.5">{ev.company}</p>
          <span className={`inline-flex items-center gap-1 mt-1.5 text-xs font-medium px-2 py-0.5 rounded-full ${v.badge}`}>
            <span className={`w-1.5 h-1.5 rounded-full ${v.dot}`} />
            {v.label}
          </span>
        </div>
      </div>

      <p className="text-sm text-gray-600 leading-relaxed">{ev.reasoning}</p>

      {ev.match_highlights.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-green-700 mb-1.5">Matches</p>
          <ul className="space-y-1">
            {ev.match_highlights.map((h, i) => (
              <li key={i} className="text-xs text-gray-600 flex gap-1.5">
                <span className="text-green-500 shrink-0">✓</span>{h}
              </li>
            ))}
          </ul>
        </div>
      )}

      {ev.gaps.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-red-600 mb-1.5">Gaps</p>
          <ul className="space-y-1">
            {ev.gaps.map((g, i) => (
              <li key={i} className="text-xs text-gray-600 flex gap-1.5">
                <span className="text-red-400 shrink-0">✗</span>{g}
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-auto pt-2 border-t border-gray-100 flex justify-between items-center">
        <span className={`text-xs px-2 py-0.5 rounded-full ${sourceColor(ev.source)}`}>{ev.source}</span>
        <ViewButton url={ev.url} />
      </div>
    </div>
  )
}

function EvaluationsTab() {
  const [filter, setFilter] = useState<'All' | 'Apply' | 'Consider' | 'Skip'>('All')
  const [search, setSearch] = useState('')
  const [remoteOnly, setRemoteOnly] = useState(true)

  // Build a url→remote lookup from jobs
  const remoteByUrl = useMemo(() =>
    new Map(jobsData.jobs.map(j => [j.url, j.remote])), [])

  const filtered = useMemo(() => evalData.evaluations.filter(ev => {
    const q = search.toLowerCase()
    const verdictMatch =
      filter === 'All' ||
      (filter === 'Apply'    && ev.verdict === 'Apply') ||
      (filter === 'Consider' && ev.verdict === 'Consider') ||
      (filter === 'Skip'     && ev.verdict === 'Discard')
    const isRemote = remoteByUrl.get(ev.url) ?? true
    return verdictMatch &&
      (!remoteOnly || isRemote) &&
      (q === '' || ev.title.toLowerCase().includes(q) || ev.company.toLowerCase().includes(q))
  }), [filter, search, remoteOnly, remoteByUrl])

  const { summary } = evalData

  return (
    <>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
        <StatCard label="Evaluated" value={evalData.total_evaluated} />
        <StatCard label="Avg score" value={`${summary.avg_score}/10`} />
        <StatCard label="Apply" value={summary.apply} />
        <StatCard label="Consider" value={summary.consider} />
      </div>

      <div className="flex flex-wrap gap-3 mb-4">
        <input type="text" placeholder="Search by title, company..."
          value={search} onChange={e => setSearch(e.target.value)}
          className="flex-1 min-w-48 px-4 py-2 rounded-lg border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <div className="flex rounded-lg border border-gray-200 bg-white overflow-hidden text-sm">
          {(['All', 'Apply', 'Consider', 'Skip'] as const).map(v => (
            <button key={v} onClick={() => setFilter(v)}
              className={`px-4 py-2 transition-colors ${filter === v ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-50'}`}>
              {v}
            </button>
          ))}
        </div>
        <button
          onClick={() => setRemoteOnly(r => !r)}
          className={`flex items-center gap-2 px-3 py-2 rounded-lg border text-sm font-medium transition-colors ${
            remoteOnly
              ? 'bg-blue-600 text-white border-blue-600'
              : 'bg-white text-gray-600 border-gray-200 hover:bg-gray-50'
          }`}
        >
          🌐 Remote only
        </button>
      </div>

      <p className="text-sm text-gray-400 mb-4">Showing {filtered.length} listings</p>

      {filtered.length === 0
        ? <div className="text-center py-16 text-gray-400">No results for that filter.</div>
        : <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filtered.map((ev, i) => <EvalCard key={`${ev.url}-${i}`} ev={ev} />)}
          </div>
      }
    </>
  )
}

// ── App shell ─────────────────────────────────────────────────────────────────

type Tab = 'evaluations' | 'jobs'

export default function App() {
  const [tab, setTab] = useState<Tab>('evaluations')

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Job Scout</h1>
          <p className="text-gray-500 mt-1">
            Search date: {jobsData.search_date} · Evaluated: {evalData.evaluation_date}
          </p>
        </div>

        <div className="flex gap-1 mb-8 border-b border-gray-200">
          {([
            { id: 'evaluations', label: `Evaluations (${evalData.total_evaluated})` },
            { id: 'jobs',        label: `All listings (${jobsData.total})` },
          ] as { id: Tab; label: string }[]).map(t => (
            <button key={t.id} onClick={() => setTab(t.id)}
              className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${
                tab === t.id ? 'border-blue-600 text-blue-600' : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}>
              {t.label}
            </button>
          ))}
        </div>

        {tab === 'evaluations' ? <EvaluationsTab /> : <JobsTab />}
      </div>
    </div>
  )
}
