export interface Paper {
  id: string;
  arxiv_id: string | null;
  title: string;
  abstract: string;
  authors: Author[];
  categories: string[];
  published_date: string;
  citation_count: number;
  pdf_url: string | null;
  source_url: string | null;
  doi: string | null;
}

export interface Author {
  name: string;
  affiliation: string | null;
  order: number;
}

export interface User {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  affiliation: string | null;
  research_interests: string[];
  is_active: boolean;
  created_at: string;
}

export interface Recommendation {
  paper: Paper;
  score: number;
  rank: number;
  strategy: string;
  explanations: Explanation[];
}

export interface Explanation {
  explanation_type: string;
  similar_paper_title: string | null;
  similar_paper_id: string | null;
  similarity_score: number;
  contribution_description: string | null;
}

export interface SavedPaper {
  id: string;
  paper_id: string;
  note: string | null;
  tags: string[];
  folder: string;
  saved_at: string;
  paper?: Paper;
}

export interface UserInteraction {
  id: string;
  paper_id: string;
  interaction_type: string;
  duration_seconds: number | null;
  rating: number | null;
  source: string | null;
  created_at: string;
}

export interface AnalyticsOverview {
  total_papers: number;
  total_users: number;
  total_categories: number;
  total_interactions: number;
  avg_papers_per_user: number;
  recommendation_metrics: RecommendationMetrics;
  top_topics: TopicTrend[];
  trending_papers: TrendingPaper[];
  user_engagement: UserEngagementMetrics;
}

export interface TopicTrend {
  topic: string;
  paper_count: number;
  avg_citations: number;
  growth_rate: number;
  trend_score: number;
}

export interface TrendingPaper {
  paper_id: string;
  title: string;
  citation_count: number;
  recent_interactions: number;
  trend_score: number;
}

export interface RecommendationMetrics {
  precision_at_1: number;
  precision_at_5: number;
  precision_at_10: number;
  recall_at_5: number;
  recall_at_10: number;
  mean_avg_precision: number;
  ndcg_at_5: number;
  ndcg_at_10: number;
  total_recommendations: number;
  click_through_rate: number;
}

export interface UserEngagementMetrics {
  total_users: number;
  active_users_7d: number;
  active_users_30d: number;
  avg_sessions_per_user: number;
  avg_session_duration: number;
  total_papers_saved: number;
  total_interactions: number;
  interaction_breakdown: Record<string, number>;
}

export interface PaperSearchResponse {
  total: number;
  page: number;
  size: number;
  query: string;
  results: Paper[];
  search_time_ms: number;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
  full_name?: string;
  affiliation?: string;
  research_interests?: string[];
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}
