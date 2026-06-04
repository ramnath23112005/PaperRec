import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { papers as papersApi, users as usersApi, recommendations as recApi } from '../services/api';
import type { Paper } from '../types';
import { BookOpen, ExternalLink, Bookmark, Clock, ThumbsUp, ChevronLeft } from 'lucide-react';
import toast from 'react-hot-toast';

export default function PaperDetail() {
  const { id } = useParams<{ id: string }>();
  const [paper, setPaper] = useState<Paper | null>(null);
  const [similar, setSimilar] = useState<Paper[]>([]);
  const [explanations, setExplanations] = useState<unknown[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      papersApi.get(id),
      papersApi.similar(id, 5),
      recApi.explain(id).catch(() => []),
    ]).then(([paperData, similarData, expData]) => {
      setPaper(paperData);
      setSimilar(similarData);
      setExplanations(expData);
      usersApi.logInteraction(id, 'view').catch(() => {});
    }).finally(() => setLoading(false));
  }, [id]);

  const handleSave = async () => {
    if (!id) return;
    setSaving(true);
    try {
      await usersApi.savePaper(id);
      toast.success('Paper saved!');
    } catch {
      toast.error('Failed to save');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" />
      </div>
    );
  }
  if (!paper) {
    return <div className="text-center py-12 text-gray-500">Paper not found</div>;
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <Link to="/papers" className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-primary-600">
        <ChevronLeft className="h-4 w-4" /> Back to papers
      </Link>

      <div className="bg-white p-6 rounded-xl border border-gray-200">
        <h1 className="text-2xl font-bold text-gray-900">{paper.title}</h1>

        <div className="flex items-center gap-3 mt-3 flex-wrap">
          {paper.authors?.map((author) => (
            <span key={author.name} className="text-sm text-gray-600">{author.name}</span>
          ))}
        </div>

        <div className="flex items-center gap-4 mt-4 text-sm text-gray-500">
          <span className="flex items-center gap-1"><Clock className="h-4 w-4" /> {new Date(paper.published_date).toLocaleDateString()}</span>
          <span>{paper.citation_count.toLocaleString()} citations</span>
          {paper.categories?.map((cat) => (
            <span key={cat} className="px-2 py-0.5 bg-primary-50 text-primary-700 rounded text-xs font-medium">{cat}</span>
          ))}
        </div>

        <p className="mt-6 text-gray-700 leading-relaxed">{paper.abstract}</p>

        <div className="flex items-center gap-3 mt-6">
          <button
            onClick={handleSave}
            disabled={saving}
            className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg text-sm font-medium hover:bg-primary-700 disabled:opacity-50 transition-colors"
          >
            <Bookmark className="h-4 w-4" />
            {saving ? 'Saving...' : 'Save Paper'}
          </button>
          {paper.pdf_url && (
            <a
              href={paper.pdf_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50"
            >
              <ExternalLink className="h-4 w-4" /> View PDF
            </a>
          )}
        </div>
      </div>

      {explanations.length > 0 && (
        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
            <ThumbsUp className="h-5 w-5 text-primary-500" />
            Why this paper is recommended
          </h2>
          <div className="space-y-2">
            {explanations.map((exp: any, i) => (
              <div key={i} className="flex items-center gap-2 text-sm text-gray-600">
                <div className={`h-2 w-2 rounded-full ${exp.similarity_score > 0.5 ? 'bg-green-500' : 'bg-yellow-500'}`} />
                <span>
                  Similarity score: <strong>{exp.similarity_score?.toFixed(3)}</strong>
                  {exp.contribution_description && ` - ${exp.contribution_description}`}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {similar.length > 0 && (
        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-primary-500" />
            Similar Papers
          </h2>
          <div className="space-y-3">
            {similar.map((s) => (
              <Link
                key={s.id}
                to={`/papers/${s.id}`}
                className="block p-4 rounded-lg border border-gray-100 hover:border-primary-100 hover:bg-primary-50/30 transition-all"
              >
                <h3 className="font-medium text-gray-900">{s.title}</h3>
                <p className="text-sm text-gray-500 mt-1">{s.authors?.map((a) => a.name).join(', ')}</p>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
