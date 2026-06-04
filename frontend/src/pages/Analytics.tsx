import { useState, useEffect } from 'react';
import { analytics as analyticsApi } from '../services/api';
import type { AnalyticsOverview, TopicTrend, TrendingPaper, RecommendationMetrics, UserEngagementMetrics } from '../types';
import { BarChart3, TrendingUp, Users, BookOpen, ThumbsUp, Target, Activity } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#ec4899'];

function MetricCard({ title, value, subtitle, icon: Icon, color }: any) {
  return (
    <div className="bg-white p-6 rounded-xl border border-gray-200">
      <div className="flex items-center justify-between mb-3">
        <p className="text-sm text-gray-500">{title}</p>
        <div className={`h-8 w-8 rounded-lg flex items-center justify-center ${color}`}>
          <Icon className="h-4 w-4 text-white" />
        </div>
      </div>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
      {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
    </div>
  );
}

export default function Analytics() {
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsApi.overview()
      .then(setOverview)
      .catch(() => null)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" />
      </div>
    );
  }

  if (!overview) {
    return <div className="text-center py-12 text-gray-500">Analytics data unavailable</div>;
  }

  const topicData = overview.top_topics.map((t) => ({
    name: t.topic,
    papers: t.paper_count,
    score: t.trend_score,
  }));

  const engagementData = overview.user_engagement.interaction_breakdown
    ? Object.entries(overview.user_engagement.interaction_breakdown).map(([name, value]) => ({ name, value }))
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <BarChart3 className="h-6 w-6 text-primary-500" />
          Analytics Dashboard
        </h1>
        <p className="text-gray-500 mt-1">Research trends, recommendation accuracy, and user engagement</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard title="Total Papers" value={overview.total_papers} icon={BookOpen} color="bg-blue-500" />
        <MetricCard title="Total Users" value={overview.total_users} icon={Users} color="bg-green-500" />
        <MetricCard title="Interactions" value={overview.total_interactions} icon={Activity} color="bg-purple-500" />
        <MetricCard title="Categories" value={overview.total_categories} icon={Target} color="bg-orange-500" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold text-gray-900 mb-4">Top Research Topics</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={topicData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} angle={-45} textAnchor="end" height={80} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="score" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold text-gray-900 mb-4">User Interaction Breakdown</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={engagementData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  dataKey="value"
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                >
                  {engagementData.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-xl border border-gray-200">
        <h2 className="font-semibold text-gray-900 mb-4">Recommendation System Metrics</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-4 bg-blue-50 rounded-lg">
            <p className="text-2xl font-bold text-blue-600">{(overview.recommendation_metrics.precision_at_5 * 100).toFixed(1)}%</p>
            <p className="text-xs text-gray-500 mt-1">Precision@5</p>
          </div>
          <div className="text-center p-4 bg-green-50 rounded-lg">
            <p className="text-2xl font-bold text-green-600">{(overview.recommendation_metrics.recall_at_10 * 100).toFixed(1)}%</p>
            <p className="text-xs text-gray-500 mt-1">Recall@10</p>
          </div>
          <div className="text-center p-4 bg-purple-50 rounded-lg">
            <p className="text-2xl font-bold text-purple-600">{overview.recommendation_metrics.ndcg_at_10.toFixed(4)}</p>
            <p className="text-xs text-gray-500 mt-1">NDCG@10</p>
          </div>
          <div className="text-center p-4 bg-orange-50 rounded-lg">
            <p className="text-2xl font-bold text-orange-600">{(overview.recommendation_metrics.click_through_rate * 100).toFixed(1)}%</p>
            <p className="text-xs text-gray-500 mt-1">Click-Through Rate</p>
          </div>
        </div>
        <div className="mt-4 grid grid-cols-3 gap-4 text-sm text-gray-500">
          <div><strong>Precision@1:</strong> {(overview.recommendation_metrics.precision_at_1 * 100).toFixed(1)}%</div>
          <div><strong>Precision@10:</strong> {(overview.recommendation_metrics.precision_at_10 * 100).toFixed(1)}%</div>
          <div><strong>Recall@5:</strong> {(overview.recommendation_metrics.recall_at_5 * 100).toFixed(1)}%</div>
          <div><strong>MAP:</strong> {overview.recommendation_metrics.mean_avg_precision.toFixed(4)}</div>
          <div><strong>NDCG@5:</strong> {overview.recommendation_metrics.ndcg_at_5.toFixed(4)}</div>
          <div><strong>Total Recs:</strong> {overview.recommendation_metrics.total_recommendations}</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold text-gray-900 mb-4">Trending Papers</h2>
          <div className="space-y-3">
            {overview.trending_papers.slice(0, 5).map((p) => (
              <div key={p.paper_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">{p.title}</p>
                  <p className="text-xs text-gray-500">{p.recent_interactions} recent interactions</p>
                </div>
                <div className="text-right ml-4">
                  <p className="text-sm font-bold text-orange-600">{p.trend_score.toFixed(0)}</p>
                  <p className="text-xs text-gray-400">trend</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold text-gray-900 mb-4">User Engagement</h2>
          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 bg-green-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-green-600">{overview.user_engagement.active_users_7d}</p>
              <p className="text-xs text-gray-500">Active Users (7d)</p>
            </div>
            <div className="p-4 bg-blue-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-blue-600">{overview.user_engagement.active_users_30d}</p>
              <p className="text-xs text-gray-500">Active Users (30d)</p>
            </div>
            <div className="p-4 bg-purple-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-purple-600">{overview.user_engagement.total_papers_saved}</p>
              <p className="text-xs text-gray-500">Papers Saved</p>
            </div>
            <div className="p-4 bg-orange-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-orange-600">{overview.user_engagement.total_interactions}</p>
              <p className="text-xs text-gray-500">Total Interactions</p>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-xl border border-gray-200">
        <h2 className="font-semibold text-gray-900 mb-4">Topics Overview</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 font-medium text-gray-500">Topic</th>
                <th className="text-right py-3 px-4 font-medium text-gray-500">Papers</th>
                <th className="text-right py-3 px-4 font-medium text-gray-500">Avg Citations</th>
                <th className="text-right py-3 px-4 font-medium text-gray-500">Trend Score</th>
              </tr>
            </thead>
            <tbody>
              {overview.top_topics.map((topic) => (
                <tr key={topic.topic} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="py-3 px-4 font-medium text-gray-900">{topic.topic}</td>
                  <td className="py-3 px-4 text-right text-gray-600">{topic.paper_count}</td>
                  <td className="py-3 px-4 text-right text-gray-600">{topic.avg_citations.toFixed(1)}</td>
                  <td className="py-3 px-4 text-right text-gray-600">{topic.trend_score.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
