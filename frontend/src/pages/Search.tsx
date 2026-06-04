import { useState, FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { search as searchApi } from '../services/api';
import type { Paper, PaperSearchResponse } from '../types';
import { Search as SearchIcon, BookOpen, Filter, X } from 'lucide-react';

export default function Search() {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState('hybrid');
  const [results, setResults] = useState<PaperSearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const [filters, setFilters] = useState({ categories: '', authors: '', date_from: '', date_to: '' });

  const handleSearch = async (e?: FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const params: Record<string, unknown> = {
        query: query.trim(),
        page: 1,
        size: 20,
        mode,
      };
      if (filters.categories) params.categories = filters.categories;
      if (filters.authors) params.authors = filters.authors;
      if (filters.date_from) params.date_from = filters.date_from;
      if (filters.date_to) params.date_to = filters.date_to;

      const data = await searchApi.all(params);
      setResults(data);
    } catch {
      setResults(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <SearchIcon className="h-6 w-6 text-primary-500" />
          Search Papers
        </h1>
        <p className="text-gray-500 mt-1">Semantic search across the research paper corpus</p>
      </div>

      <form onSubmit={handleSearch} className="space-y-4">
        <div className="flex gap-3">
          <div className="flex-1 relative">
            <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search papers by title, abstract, or topic..."
              className="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
            />
          </div>
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="px-6 py-3 bg-primary-600 text-white rounded-xl font-medium hover:bg-primary-700 disabled:opacity-50 transition-colors"
          >
            {loading ? 'Searching...' : 'Search'}
          </button>
        </div>

        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 bg-white border border-gray-200 rounded-lg p-1">
            {['hybrid', 'semantic', 'keyword'].map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setMode(m)}
                className={`px-3 py-1.5 text-sm rounded-md font-medium transition-colors ${
                  mode === m ? 'bg-primary-100 text-primary-700' : 'text-gray-500 hover:text-gray-700'
                }`}
              >
                {m.charAt(0).toUpperCase() + m.slice(1)}
              </button>
            ))}
          </div>
          <button
            type="button"
            onClick={() => setShowFilters(!showFilters)}
            className="flex items-center gap-1 px-3 py-1.5 text-sm text-gray-500 hover:text-gray-700 border border-gray-200 rounded-lg"
          >
            <Filter className="h-4 w-4" />
            Filters
            {showFilters && <X className="h-3 w-3" />}
          </button>
        </div>

        {showFilters && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 p-4 bg-white border border-gray-200 rounded-xl">
            <div>
              <label className="block text-xs font-medium text-gray-500 mb-1">Categories</label>
              <input type="text" value={filters.categories} onChange={(e) => setFilters({ ...filters, categories: e.target.value })}
                placeholder="cs.LG, cs.CV" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:ring-2 focus:ring-primary-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-500 mb-1">Authors</label>
              <input type="text" value={filters.authors} onChange={(e) => setFilters({ ...filters, authors: e.target.value })}
                placeholder="Vaswani, He" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:ring-2 focus:ring-primary-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-500 mb-1">Date From</label>
              <input type="date" value={filters.date_from} onChange={(e) => setFilters({ ...filters, date_from: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:ring-2 focus:ring-primary-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-500 mb-1">Date To</label>
              <input type="date" value={filters.date_to} onChange={(e) => setFilters({ ...filters, date_to: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:ring-2 focus:ring-primary-500" />
            </div>
          </div>
        )}
      </form>

      {results && (
        <div>
          <p className="text-sm text-gray-500 mb-3">
            Found {results.total} results for "{results.query}" in {results.search_time_ms.toFixed(0)}ms
          </p>
          <div className="space-y-3">
            {results.results.map((paper) => (
              <Link
                key={paper.id}
                to={`/papers/${paper.id}`}
                className="block bg-white p-5 rounded-xl border border-gray-200 hover:border-primary-200 hover:shadow-sm transition-all"
              >
                <h2 className="font-semibold text-gray-900">{paper.title}</h2>
                <p className="text-sm text-gray-500 mt-1 line-clamp-2">{paper.abstract}</p>
                <div className="flex items-center gap-4 mt-3 text-xs text-gray-400">
                  <span className="text-gray-600">{paper.authors?.slice(0, 3).map((a) => a.name).join(', ')}</span>
                  <span>{paper.citation_count.toLocaleString()} citations</span>
                  <span className="px-2 py-0.5 bg-gray-100 rounded">{paper.categories?.[0]}</span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
