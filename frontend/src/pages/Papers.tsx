import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { papers as papersApi } from '../services/api';
import type { Paper } from '../types';
import { BookOpen, ChevronDown, ArrowUpDown } from 'lucide-react';

export default function Papers() {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [sort, setSort] = useState('date');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    papersApi.list(page, 20, sort)
      .then((data) => {
        setPapers(data.results);
        setTotal(data.total);
      })
      .finally(() => setLoading(false));
  }, [page, sort]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Papers</h1>
          <p className="text-gray-500 mt-1">{total} papers in the database</p>
        </div>
        <select
          value={sort}
          onChange={(e) => { setSort(e.target.value); setPage(1); }}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none"
        >
          <option value="date">Newest First</option>
          <option value="citations">Most Cited</option>
        </select>
      </div>

      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" />
        </div>
      ) : (
        <div className="space-y-3">
          {papers.map((paper) => (
            <Link
              key={paper.id}
              to={`/papers/${paper.id}`}
              className="block bg-white p-5 rounded-xl border border-gray-200 hover:border-primary-200 hover:shadow-sm transition-all"
            >
              <h2 className="font-semibold text-gray-900">{paper.title}</h2>
              <p className="text-sm text-gray-500 mt-1 line-clamp-2">{paper.abstract}</p>
              <div className="flex items-center gap-4 mt-3 text-xs text-gray-400">
                <span className="font-medium text-gray-600">
                  {paper.authors?.slice(0, 3).map((a) => a.name).join(', ')}
                  {paper.authors?.length > 3 ? ' et al.' : ''}
                </span>
                <span>{paper.citation_count.toLocaleString()} citations</span>
                <span className="px-2 py-0.5 bg-gray-100 rounded">{paper.categories?.[0] || 'N/A'}</span>
                <span>{new Date(paper.published_date).toLocaleDateString()}</span>
              </div>
            </Link>
          ))}
        </div>
      )}

      {total > 20 && (
        <div className="flex justify-center gap-2">
          <button
            onClick={() => setPage(Math.max(1, page - 1))}
            disabled={page === 1}
            className="px-4 py-2 border border-gray-300 rounded-lg text-sm disabled:opacity-50 hover:bg-gray-50"
          >
            Previous
          </button>
          <span className="px-4 py-2 text-sm text-gray-500">
            Page {page} of {Math.ceil(total / 20)}
          </span>
          <button
            onClick={() => setPage(page + 1)}
            disabled={page >= Math.ceil(total / 20)}
            className="px-4 py-2 border border-gray-300 rounded-lg text-sm disabled:opacity-50 hover:bg-gray-50"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
