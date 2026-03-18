export interface Job {
  title: string
  company: string
  url: string
  source: string
  technologies: string[]
  salary: string
  remote: boolean
  posted_date: string
  description: string
}

export interface JobsData {
  search_date: string
  total: number
  jobs: Job[]
}

export interface Evaluation {
  title: string
  company: string
  url: string
  source: string
  score: number
  verdict: 'Aplicar' | 'Considerar' | 'Descartar'
  match_highlights: string[]
  gaps: string[]
  reasoning: string
}

export interface EvaluationsData {
  evaluation_date: string
  total_evaluated: number
  summary: {
    apply: number
    consider: number
    discard: number
    avg_score: number
  }
  evaluations: Evaluation[]
}
