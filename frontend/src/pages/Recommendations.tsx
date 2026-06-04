import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { recommendations as recApi } from '../services/api';
import type { Recommendation } from '../types';
import { ThumbsUp, Info, Layers, TrendingUp, Clock, Users } from 'lucide-react';

const strategyIcons: Record<string, typeof ThumbsUp> = {
  content_based: Layers,
  collaborative: Users,
  hybrid: ThumbsUp,
  trending: TrendingUp,
  freshness: Clock,
};

const strategyColors: Record<string, string> = {
  content_based: 'bg-blue-50 text-blue-700',
  collaborative: 'bg-green-50 text-green-700',
  hybrid: 'bg-purple-50 text-purple-700',
  trending: 'bg-orange-50 text-orange-700',
  freshness: 'bg-teal-50 text-teal-700',
};

export default function Recommendations() {
  const [recs, setRecs] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    recApi.get(20)
      .then(setRecs)
      .catch(() => setRecs([]))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <ThumbsUp className="h-6 w-6 text-primary-500" />
          Recommendations
        </h1>
        <p className="text-gray-500 mt-1">Personalized paper recommendations based on your interests and reading history</p>
      </div>

      {recs.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <ThumbsUp className="h-12 w-12 mx-auto mb-3 text-gray-300" />
          <p>No recommendations yet. Start by exploring papers and saving your interests.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {recs.map((rec) => {
            const Icon = strategyIcons[rec.strategy] || ThumbsUp;
            const colorClass = strategyColors[rec.strategy] || 'bg-gray-50 text-gray-700';

            return (
              <div key={`${rec.paper.id}-${rec.rank}`} className="bg-white p-5 rounded-xl border border-gray-200 hover:shadow-sm transition-all">
                <div className="flex items-start gap-4">
                  <div className="flex-shrink-0 w-10 h-10 rounded-full bg-primary-50 flex items-center justify-center text-primary-700 font-bold text-sm">
                    {rec.rank}
                  </div>
                  <div className="flex-1 min-w-0">
                    <Link to={`/papers/${rec.paper.id}`} className="font-semibold text-gray-900 hover:text-primary-600">
                      {rec.paper.title}
                    </Link>
                    <p className="text-sm text-gray-500 mt-1">
                      {rec.paper.authors?.slice(0, 3).map((a) => a.name).join(', ')}
                    </p>
                    <p className="text-sm text-gray-400 mt-1 line-clamp-2">{rec.paper.abstract}</p>
                    <div className="flex items-center gap-3 mt-3 flex-wrap">
                      <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium ${colorClass}`}>
                        <Icon className="h-3 w-3" />
                        {rec.strategy.replace('_', ' ')}
                      </span>
                      <span className="text-xs text-gray-400">
                        Score: <strong>{rec.score.toFixed(4)}</strong>
                      </span>
                      <span className="text-xs text-gray-400">{rec.paper.citation_count.toLocaleString()} citations</span>
                    </div>

                    {rec.explanations && rec.explanations.length > 0 && (
                      <details className="mt-3">
                        <summary className="text-xs text-gray-500 cursor-pointer hover:text-primary-600 flex items-center gap-1">
                          <Info className="h-3 w-3" />
                          Why this recommendation?
                        </summary>
                        <div className="mt-2 space-y-1 pl-2">
                          {rec.explanations.map((exp, i) => (
                            <p key={i} className="text-xs text-gray-500">
                              <span className="font-medium capitalize">{exp.strategy}:</span>{' '}
                              Score {exp.score.toFixed(4)} (weight: {exp.weight})
                            </p>
                          ))}
                        </div>
                      </details>
                    )}
                  </div>
                  <div className="flex-shrink-0 text-right">
                    <div className="text-sm font-bold text-primary-600">#{rec.rank}</div>
                    <div className="text-xs text-gray-400">rank</div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
