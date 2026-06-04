import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { papers as papersApi, recommendations as recApi } from '../services/api';
import type { Paper, Recommendation } from '../types';
import { BookOpen, TrendingUp, ThumbsUp, Bookmark, ArrowRight, Clock } from 'lucide-react';

export default function Dashboard() {
  const { user } = useAuth();
  const [trending, setTrending] = useState<Paper[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      papersApi.trending(10),
      recApi.get(10).catch(() => []),
    ]).then(([trendingData, recData]) => {
      setTrending(trendingData);
      setRecommendations(recData);
    }).finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Welcome back{user?.full_name ? `, ${user.full_name}` : ''}</h1>
        <p className="text-gray-500 mt-1">Discover research papers tailored to your interests</p>
      </div>

      {user?.research_interests && user.research_interests.length > 0 && (
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-sm text-gray-500">Interests:</span>
          {user.research_interests.map((interest) => (
            <span key={interest} className="px-3 py-1 bg-primary-50 text-primary-700 rounded-full text-sm font-medium">
              {interest}
            </span>
          ))}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Link to="/papers" className="bg-white p-6 rounded-xl border border-gray-200 hover:shadow-md transition-shadow">
          <div className="flex items-center gap-3 mb-3">
            <div className="h-10 w-10 bg-blue-100 rounded-lg flex items-center justify-center">
              <BookOpen className="h-5 w-5 text-blue-600" />
            </div>
            <div>
              <p className="text-2xl font-bold">{trending.length}+</p>
              <p className="text-sm text-gray-500">Papers Available</p>
            </div>
          </div>
        </Link>
        <Link to="/recommendations" className="bg-white p-6 rounded-xl border border-gray-200 hover:shadow-md transition-shadow">
          <div className="flex items-center gap-3 mb-3">
            <div className="h-10 w-10 bg-green-100 rounded-lg flex items-center justify-center">
              <ThumbsUp className="h-5 w-5 text-green-600" />
            </div>
            <div>
              <p className="text-2xl font-bold">{recommendations.length}</p>
              <p className="text-sm text-gray-500">Recommendations</p>
            </div>
          </div>
        </Link>
        <Link to="/analytics" className="bg-white p-6 rounded-xl border border-gray-200 hover:shadow-md transition-shadow">
          <div className="flex items-center gap-3 mb-3">
            <div className="h-10 w-10 bg-purple-100 rounded-lg flex items-center justify-center">
              <TrendingUp className="h-5 w-5 text-purple-600" />
            </div>
            <div>
              <p className="text-2xl font-bold">Trending</p>
              <p className="text-sm text-gray-500">Research Topics</p>
            </div>
          </div>
        </Link>
      </div>

      {recommendations.length > 0 && (
        <section>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <ThumbsUp className="h-5 w-5 text-primary-500" />
              Recommended for You
            </h2>
            <Link to="/recommendations" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View All <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
          <div className="space-y-3">
            {recommendations.slice(0, 5).map((rec) => (
              <Link
                key={rec.paper.id}
                to={`/papers/${rec.paper.id}`}
                className="block bg-white p-4 rounded-xl border border-gray-200 hover:border-primary-200 hover:shadow-sm transition-all"
              >
                <div className="flex justify-between items-start gap-4">
                  <div className="flex-1 min-w-0">
                    <h3 className="font-medium text-gray-900 truncate">{rec.paper.title}</h3>
                    <p className="text-sm text-gray-500 mt-1 truncate">
                      {rec.paper.authors?.map((a) => a.name).join(', ')}
                    </p>
                    <div className="flex items-center gap-3 mt-2">
                      <span className="text-xs bg-primary-50 text-primary-700 px-2 py-0.5 rounded font-medium">
                        {rec.strategy}
                      </span>
                      <span className="text-xs text-gray-400">{rec.paper.citation_count} citations</span>
                    </div>
                  </div>
                  <div className="text-right flex-shrink-0">
                    <div className="text-lg font-bold text-primary-600">{rec.score.toFixed(2)}</div>
                    <div className="text-xs text-gray-400">score</div>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-orange-500" />
            Trending Papers
          </h2>
          <Link to="/papers" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
            Browse All <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {trending.map((paper) => (
            <Link
              key={paper.id}
              to={`/papers/${paper.id}`}
              className="bg-white p-4 rounded-xl border border-gray-200 hover:border-orange-200 hover:shadow-sm transition-all"
            >
              <h3 className="font-medium text-gray-900 truncate">{paper.title}</h3>
              <p className="text-sm text-gray-500 mt-1 truncate">
                {paper.authors?.map((a) => a.name).join(', ')}
              </p>
              <div className="flex items-center gap-3 mt-2 text-xs text-gray-400">
                <span>{paper.citation_count.toLocaleString()} citations</span>
                <span>{paper.categories?.join(', ')}</span>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
