import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { users as usersApi } from '../services/api';
import type { SavedPaper } from '../types';
import { Bookmark, Trash2, FolderOpen } from 'lucide-react';
import toast from 'react-hot-toast';

export default function Saved() {
  const [saved, setSaved] = useState<SavedPaper[]>([]);
  const [folder, setFolder] = useState<string | undefined>(undefined);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    usersApi.getSaved(folder)
      .then(setSaved)
      .catch(() => setSaved([]))
      .finally(() => setLoading(false));
  }, [folder]);

  const handleUnsave = async (paperId: string) => {
    try {
      await usersApi.unsavePaper(paperId);
      setSaved((prev) => prev.filter((s) => s.paper_id !== paperId));
      toast.success('Paper removed');
    } catch {
      toast.error('Failed to remove');
    }
  };

  const folders = [...new Set(saved.map((s) => s.folder))];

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
          <Bookmark className="h-6 w-6 text-primary-500" />
          Saved Papers
        </h1>
        <p className="text-gray-500 mt-1">{saved.length} papers saved</p>
      </div>

      {folders.length > 0 && (
        <div className="flex items-center gap-2 flex-wrap">
          <button
            onClick={() => setFolder(undefined)}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              !folder ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            All
          </button>
          {folders.map((f) => (
            <button
              key={f}
              onClick={() => setFolder(f)}
              className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                folder === f ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              <FolderOpen className="h-3 w-3" />
              {f}
            </button>
          ))}
        </div>
      )}

      {saved.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <Bookmark className="h-12 w-12 mx-auto mb-3 text-gray-300" />
          <p>No saved papers yet. Browse papers and save them for later.</p>
          <Link to="/papers" className="text-primary-600 hover:text-primary-700 font-medium mt-2 inline-block">
            Browse Papers
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {saved.map((item) => (
            <div key={item.id} className="bg-white p-5 rounded-xl border border-gray-200">
              {item.paper && (
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <Link to={`/papers/${item.paper_id}`} className="font-semibold text-gray-900 hover:text-primary-600">
                      {item.paper.title}
                    </Link>
                    <p className="text-sm text-gray-500 mt-1">{item.paper.authors?.map((a) => a.name).join(', ')}</p>
                    <div className="flex items-center gap-3 mt-2 text-xs text-gray-400">
                      <span className="px-2 py-0.5 bg-gray-100 rounded text-gray-600">{item.folder}</span>
                      <span>{item.paper.citation_count} citations</span>
                      <span>Saved {new Date(item.saved_at).toLocaleDateString()}</span>
                    </div>
                  </div>
                  <button
                    onClick={() => handleUnsave(item.paper_id)}
                    className="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
