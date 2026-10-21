import React, { useState, useEffect } from 'react';
import {
  Database,
  Search,
  Plus,
  ShieldCheck,
  History,
  Trash2,
  Edit3,
  RotateCcw,
  Tag,
  CheckCircle2,
  Calendar
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Badge } from '../../components/ui/Badge';
import { Input } from '../../components/ui/Input';
import { Textarea } from '../../components/ui/Textarea';
import { Modal } from '../../components/ui/Modal';
import { api } from '../../services/apiClient';
import { UserMemory, VerifiedMemory } from '../../types';

export const MemoryView: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [memories, setMemories] = useState<UserMemory[]>([]);
  const [verifiedFixes, setVerifiedFixes] = useState<VerifiedMemory[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeCategory, setActiveCategory] = useState<string>('all');
  
  // Modals
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newContent, setNewContent] = useState('');
  const [newCategory, setNewCategory] = useState('general');
  const [editingMemory, setEditingMemory] = useState<UserMemory | null>(null);
  const [editTitle, setEditTitle] = useState('');
  const [editContent, setEditContent] = useState('');

  useEffect(() => {
    loadMemories();
  }, []);

  const loadMemories = async () => {
    setLoading(true);
    try {
      const data = await api.getMemories();
      setMemories(data.memories);
      setVerifiedFixes(data.verified_coding_fixes);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      await loadMemories();
      return;
    }
    setLoading(true);
    try {
      const res = await api.searchMemories(searchQuery.trim());
      setMemories(res.user_matches);
      // Map coding matches
      setVerifiedFixes(res.coding_matches.map((m: any) => ({
        id: m.id,
        bug_title: m.bug_title,
        root_cause: m.root_cause,
        patch_id: m.patch_id,
        verification_status: m.verification_status,
        version: 1,
        created_at: m.created_at
      })));
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  const handleCreateMemory = async () => {
    if (!newTitle.trim() || !newContent.trim()) return;
    try {
      await api.createMemory({
        title: newTitle.trim(),
        content: newContent.trim(),
        category: newCategory,
      });
      setIsCreateOpen(false);
      setNewTitle('');
      setNewContent('');
      await loadMemories();
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleUpdateMemory = async () => {
    if (!editingMemory) return;
    try {
      await api.updateMemory(editingMemory.id, {
        title: editTitle.trim(),
        content: editContent.trim(),
        rationale: 'Updated via Google Drive-style memory inspector',
      });
      setEditingMemory(null);
      await loadMemories();
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleDeleteMemory = async (id: string) => {
    if (!confirm('Are you sure you want to delete this memory?')) return;
    try {
      await api.deleteMemory(id);
      await loadMemories();
    } catch (err: any) {
      alert(err.message);
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6 py-4">
      {/* Search Header */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
        <form onSubmit={handleSearch} className="w-full sm:max-w-md relative">
          <Input
            placeholder="Search previous bugs, root causes, and verified fixes..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            icon={<Search className="w-4 h-4" />}
          />
        </form>

        <Button
          variant="primary"
          size="sm"
          onClick={() => setIsCreateOpen(true)}
          icon={<Plus className="w-4 h-4" />}
        >
          Add Knowledge Record
        </Button>
      </div>

      {/* Category Pills */}
      <div className="flex gap-2 overflow-x-auto pb-1">
        {['all', 'verified_fixes', 'guidelines', 'research', 'general'].map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`px-3 py-1.5 rounded-full text-xs font-medium capitalize transition-colors ${
              activeCategory === cat
                ? 'bg-google-blue text-white dark:bg-dark-blue dark:text-dark-bg'
                : 'bg-gray-100 dark:bg-dark-elevated text-google-subtext dark:text-dark-subtext hover:text-google-text'
            }`}
          >
            {cat.replace('_', ' ')}
          </button>
        ))}
      </div>

      {/* Verified Coding Fixes Section */}
      {(activeCategory === 'all' || activeCategory === 'verified_fixes') && verifiedFixes.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-google-subtext">
            <ShieldCheck className="w-4 h-4 text-google-green" />
            Verified Coding Fixes (Docker Isolated Proofs)
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {verifiedFixes.map((vf) => (
              <Card key={vf.id} className="p-4 space-y-2 border-green-200 dark:border-green-900/40 bg-green-50/20 dark:bg-green-950/10">
                <div className="flex items-start justify-between gap-2">
                  <h4 className="font-semibold text-sm text-google-text dark:text-dark-text">{vf.bug_title}</h4>
                  <Badge variant="green">Verified Fix</Badge>
                </div>
                <p className="text-xs text-google-subtext dark:text-dark-subtext line-clamp-2">
                  {vf.root_cause}
                </p>
                <div className="text-[11px] text-google-subtext flex items-center justify-between pt-2 border-t border-green-100 dark:border-green-900/30">
                  <span>Version {vf.version}</span>
                  <span>{vf.created_at ? new Date(vf.created_at).toLocaleDateString() : 'Recent'}</span>
                </div>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* General Memories List */}
      <div className="space-y-3">
        <div className="text-xs font-semibold uppercase tracking-wider text-google-subtext">
          General Knowledge & Reusable Instructions ({memories.length})
        </div>

        {memories.length === 0 ? (
          <Card className="p-8 text-center text-google-subtext text-xs">
            No memories found matching your search.
          </Card>
        ) : (
          <div className="space-y-2">
            {memories.map((m) => (
              <Card key={m.id} className="p-4 flex items-center justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <h4 className="font-semibold text-sm text-google-text dark:text-dark-text">{m.title}</h4>
                    <span className="px-2 py-0.5 rounded text-[10px] bg-gray-100 dark:bg-dark-elevated text-google-subtext capitalize">
                      {m.category}
                    </span>
                    <span className="text-[10px] text-google-subtext">v{m.version}</span>
                  </div>
                  <p className="text-xs text-google-subtext dark:text-dark-subtext line-clamp-1">{m.content}</p>
                </div>

                <div className="flex items-center gap-2 flex-shrink-0">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      setEditingMemory(m);
                      setEditTitle(m.title);
                      setEditContent(m.content);
                    }}
                    icon={<Edit3 className="w-3.5 h-3.5" />}
                  >
                    Edit
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-google-red"
                    onClick={() => handleDeleteMemory(m.id)}
                    icon={<Trash2 className="w-3.5 h-3.5" />}
                  >
                    Delete
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>

      {/* Create Memory Modal */}
      {isCreateOpen && (
        <Modal
          isOpen={true}
          onClose={() => setIsCreateOpen(false)}
          title="Add Knowledge Record"
          description="Save reusable guidelines, research summaries, or preferences."
        >
          <div className="space-y-4">
            <Input
              label="Memory Title"
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              placeholder="e.g. FastAPI Async Database Best Practices"
            />

            <div>
              <label className="block text-xs font-medium text-google-subtext mb-1">Category</label>
              <select
                className="w-full bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl px-3 py-2 text-sm"
                value={newCategory}
                onChange={(e) => setNewCategory(e.target.value)}
              >
                <option value="general">General</option>
                <option value="guidelines">Engineering Guidelines</option>
                <option value="research">Research Finding</option>
                <option value="preference">User Preference</option>
              </select>
            </div>

            <Textarea
              label="Content"
              rows={4}
              value={newContent}
              onChange={(e) => setNewContent(e.target.value)}
              placeholder="Enter detailed knowledge content..."
            />

            <div className="flex justify-end gap-2 pt-3 border-t border-google-border dark:border-dark-border">
              <Button variant="ghost" size="sm" onClick={() => setIsCreateOpen(false)}>
                Cancel
              </Button>
              <Button variant="primary" size="sm" onClick={handleCreateMemory}>
                Save Knowledge
              </Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Edit Memory Modal */}
      {editingMemory && (
        <Modal
          isOpen={true}
          onClose={() => setEditingMemory(null)}
          title={`Edit: ${editingMemory.title} (v${editingMemory.version})`}
          description="Editing creates a tracked new version in persistent history."
        >
          <div className="space-y-4">
            <Input
              label="Title"
              value={editTitle}
              onChange={(e) => setEditTitle(e.target.value)}
            />
            <Textarea
              label="Content"
              rows={5}
              value={editContent}
              onChange={(e) => setEditContent(e.target.value)}
            />
            <div className="flex justify-end gap-2 pt-3 border-t border-google-border dark:border-dark-border">
              <Button variant="ghost" size="sm" onClick={() => setEditingMemory(null)}>
                Cancel
              </Button>
              <Button variant="primary" size="sm" onClick={handleUpdateMemory}>
                Save as Version {editingMemory.version + 1}
              </Button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
};
