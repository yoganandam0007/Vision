import React, { useState, useEffect } from 'react';
import {
  Terminal,
  Upload,
  GitBranch,
  PlayCircle,
  FileCode,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  RotateCcw,
  Download,
  ThumbsUp,
  ThumbsDown,
  Clock,
  ShieldAlert,
  Loader2,
  Folder,
  FileText,
  Search,
  ExternalLink
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Badge } from '../../components/ui/Badge';
import { Modal } from '../../components/ui/Modal';
import { Input } from '../../components/ui/Input';
import { Textarea } from '../../components/ui/Textarea';
import { Tabs } from '../../components/ui/Tabs';
import { api } from '../../services/apiClient';
import { Project, JobDetails, Attempt } from '../../types';

export const CodingWorkspaceView: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'new_job' | 'active_job' | 'history'>('new_job');
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>('');
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  
  // Wizard state
  const [wizardStep, setWizardStep] = useState<1 | 2 | 3>(1);
  const [projectName, setProjectName] = useState('My Python Project');
  const [zipFile, setZipFile] = useState<File | null>(null);
  const [gitUrl, setGitUrl] = useState('');
  const [bugTitle, setBugTitle] = useState('Division by zero crashes calculator');
  const [bugDesc, setBugDesc] = useState('When dividing by zero, the application raises an unhandled ZeroDivisionError instead of handling the edge case.');
  const [traceback, setTraceback] = useState('ZeroDivisionError: division by zero in calculator/core.py:18');
  const [expectedBehavior, setExpectedBehavior] = useState('Returns None or raises ValueError("Cannot divide by zero")');
  const [actualBehavior, setActualBehavior] = useState('Unhandled ZeroDivisionError exception');
  const [affectedFile, setAffectedFile] = useState('calculator/core.py');
  const [submitting, setSubmitting] = useState(false);

  // Active Job state
  const [activeJobId, setActiveJobId] = useState<string | null>(null);
  const [jobDetails, setJobDetails] = useState<JobDetails | null>(null);
  const [fileTree, setFileTree] = useState<{ path: string; name: string; is_dir: boolean; size: number }[]>([]);
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [fileContent, setFileContent] = useState<string>('');
  const [diffViewMode, setDiffViewMode] = useState<'unified' | 'side-by-side'>('unified');

  // Load existing projects on mount
  useEffect(() => {
    loadProjects();
  }, []);

  // Poll active job details
  useEffect(() => {
    if (!activeJobId) return;
    let interval: any;

    const pollJob = async () => {
      try {
        const data = await api.getJobDetails(activeJobId);
        setJobDetails(data);
        if (['COMPLETED', 'PASSED', 'FAILED', 'UNRESOLVED', 'CANCELLED'].includes(data.status)) {
          clearInterval(interval);
        }
      } catch {
        // ignore
      }
    };

    pollJob();
    interval = setInterval(pollJob, 2000);
    return () => clearInterval(interval);
  }, [activeJobId]);

  // Load project file tree when project is selected
  useEffect(() => {
    if (selectedProjectId) {
      api.getProjectFiles(selectedProjectId).then(res => setFileTree(res.files)).catch(() => {});
    }
  }, [selectedProjectId]);

  const loadProjects = async () => {
    try {
      const data = await api.getProjects();
      setProjects(data.projects);
      if (data.projects.length > 0 && !selectedProjectId) {
        setSelectedProjectId(data.projects[0].id);
        setSelectedProject(data.projects[0]);
      }
    } catch {
      // ignore
    }
  };

  const handleUploadZip = async () => {
    if (!zipFile) return;
    setSubmitting(true);
    try {
      const p = await api.uploadProject(projectName, zipFile);
      await loadProjects();
      setSelectedProjectId(p.id);
      setSelectedProject(p);
      setWizardStep(2);
    } catch (err: any) {
      alert(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleImportGit = async () => {
    if (!gitUrl.trim()) return;
    setSubmitting(true);
    try {
      const p = await api.importGitProject({ name: projectName, git_url: gitUrl.trim() });
      await loadProjects();
      setSelectedProjectId(p.id);
      setSelectedProject(p);
      setWizardStep(2);
    } catch (err: any) {
      alert(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleLoadDemo = async () => {
    setSubmitting(true);
    try {
      const p = await api.loadDemoProject();
      await loadProjects();
      setSelectedProjectId(p.id);
      setSelectedProject(p);
      if (p.sample_bug) {
        setBugTitle(p.sample_bug.title);
        setBugDesc(p.sample_bug.description);
        setAffectedFile(p.sample_bug.affected_file);
      }
      setWizardStep(2);
    } catch (err: any) {
      alert(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleLaunchJob = async () => {
    if (!selectedProjectId) {
      alert('Please select or upload a project first.');
      return;
    }
    setSubmitting(true);
    try {
      const job = await api.createJob({
        project_id: selectedProjectId,
        title: bugTitle,
        description: bugDesc,
        error_traceback: traceback,
        expected_behavior: expectedBehavior,
        actual_behavior: actualBehavior,
        affected_file: affectedFile,
        model_name: 'default',
        mock_sandbox: false,
      });
      setActiveJobId(job.id);
      setActiveTab('active_job');
    } catch (err: any) {
      alert(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleSelectFile = async (path: string) => {
    setSelectedFile(path);
    if (!selectedProjectId) return;
    try {
      const res = await api.getFileContent(selectedProjectId, path);
      setFileContent(res.content);
    } catch (err: any) {
      setFileContent(`Error loading file: ${err.message}`);
    }
  };

  const handleApprovePatch = async (patchId: string) => {
    try {
      await api.approvePatch(patchId);
      if (activeJobId) {
        const data = await api.getJobDetails(activeJobId);
        setJobDetails(data);
      }
      alert('Patch approved by developer!');
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleRejectPatch = async (patchId: string) => {
    if (!confirm('Rejecting this patch will roll back workspace changes to the pre-attempt state. Continue?')) return;
    try {
      await api.rejectPatch(patchId);
      if (activeJobId) {
        const data = await api.getJobDetails(activeJobId);
        setJobDetails(data);
      }
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleRollbackWorkspace = async (patchId: string) => {
    if (!confirm('Roll back workspace files to the pre-patch baseline snapshot?')) return;
    try {
      await api.rollbackPatch(patchId);
      alert('Workspace rolled back successfully.');
      if (selectedProjectId) {
        const res = await api.getProjectFiles(selectedProjectId);
        setFileTree(res.files);
      }
    } catch (err: any) {
      alert(err.message);
    }
  };

  const latestAttempt = jobDetails?.attempts[jobDetails.attempts.length - 1];

  return (
    <div className="max-w-6xl mx-auto space-y-6 py-4">
      {/* Top Mode Tabs */}
      <Tabs
        activeTab={activeTab}
        onChange={(t) => setActiveTab(t as any)}
        tabs={[
          { id: 'new_job', label: 'New Debugging Job', icon: <Terminal className="w-4 h-4" /> },
          { id: 'active_job', label: 'Live Debug Workspace', icon: <PlayCircle className="w-4 h-4" />, badge: activeJobId ? 'Active' : undefined },
        ]}
      />

      {/* VIEW: NEW JOB WIZARD */}
      {activeTab === 'new_job' && (
        <div className="space-y-6">
          {/* Wizard step indicator */}
          <div className="flex items-center justify-between max-w-xl mx-auto px-4 py-2 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-full text-xs font-medium">
            <span className={wizardStep === 1 ? 'text-google-blue dark:text-dark-blue font-bold' : 'text-google-subtext'}>
              1. Select Project
            </span>
            <span>→</span>
            <span className={wizardStep === 2 ? 'text-google-blue dark:text-dark-blue font-bold' : 'text-google-subtext'}>
              2. Describe Problem
            </span>
            <span>→</span>
            <span className={wizardStep === 3 ? 'text-google-blue dark:text-dark-blue font-bold' : 'text-google-subtext'}>
              3. Review & Launch
            </span>
          </div>

          {/* STEP 1: Select Project */}
          {wizardStep === 1 && (
            <Card className="p-6 max-w-2xl mx-auto space-y-5">
              <div>
                <h3 className="text-base font-semibold text-google-text dark:text-dark-text">Step 1: Choose or Upload Python Repository</h3>
                <p className="text-xs text-google-subtext dark:text-dark-subtext mt-1">
                  Upload a repository ZIP archive, import via Git clone, or load the included broken calculator demo.
                </p>
              </div>

              {/* Demo 1-click option */}
              <div className="p-4 bg-emerald-50/50 dark:bg-emerald-950/20 border border-emerald-200 dark:border-emerald-800 rounded-xl flex items-center justify-between">
                <div>
                  <h4 className="text-xs font-semibold text-emerald-800 dark:text-emerald-300">Quick Start: Python Demo Project</h4>
                  <p className="text-[11px] text-emerald-700/80 dark:text-emerald-400 mt-0.5">
                    Pre-bundled calculator repository with a failing pytest zero-division unit test.
                  </p>
                </div>
                <Button variant="primary" size="sm" onClick={handleLoadDemo} loading={submitting}>
                  Load Demo Project
                </Button>
              </div>

              {/* Upload ZIP */}
              <div className="space-y-3 pt-2">
                <Input
                  label="Project Name"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                />

                <div className="border-2 border-dashed border-google-border dark:border-dark-border rounded-xl p-6 text-center hover:border-google-blue transition-colors">
                  <Upload className="w-8 h-8 text-google-subtext mx-auto mb-2" />
                  <div className="text-xs font-medium text-google-text dark:text-dark-text">
                    Drag and drop your Python ZIP archive here
                  </div>
                  <p className="text-[11px] text-google-subtext mt-1">Max 50MB. Zip Slip protection actively validated.</p>
                  <input
                    type="file"
                    accept=".zip"
                    className="mt-3 text-xs"
                    onChange={(e) => setZipFile(e.target.files?.[0] || null)}
                  />
                  {zipFile && (
                    <div className="mt-3">
                      <Button variant="secondary" size="sm" onClick={handleUploadZip} loading={submitting}>
                        Upload & Extract Archive
                      </Button>
                    </div>
                  )}
                </div>
              </div>

              {/* Existing projects selector */}
              {projects.length > 0 && (
                <div className="pt-2 border-t border-google-border dark:border-dark-border">
                  <label className="block text-xs font-medium text-google-subtext mb-1.5">
                    Or select an existing imported project:
                  </label>
                  <select
                    className="w-full bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl px-3 py-2 text-sm text-google-text dark:text-dark-text"
                    value={selectedProjectId}
                    onChange={(e) => {
                      setSelectedProjectId(e.target.value);
                      const p = projects.find(x => x.id === e.target.value);
                      setSelectedProject(p || null);
                    }}
                  >
                    {projects.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name} ({p.file_count} files, {p.source_type})
                      </option>
                    ))}
                  </select>
                </div>
              )}

              <div className="flex justify-end pt-3">
                <Button
                  variant="primary"
                  size="sm"
                  disabled={!selectedProjectId}
                  onClick={() => setWizardStep(2)}
                >
                  Continue to Step 2
                </Button>
              </div>
            </Card>
          )}

          {/* STEP 2: Describe Bug */}
          {wizardStep === 2 && (
            <Card className="p-6 max-w-2xl mx-auto space-y-4">
              <div>
                <h3 className="text-base font-semibold text-google-text dark:text-dark-text">Step 2: Describe the Problem</h3>
                <p className="text-xs text-google-subtext dark:text-dark-subtext mt-1">
                  Selected Project: <strong>{selectedProject?.name || selectedProjectId}</strong>
                </p>
              </div>

              <Input
                label="Bug Title"
                value={bugTitle}
                onChange={(e) => setBugTitle(e.target.value)}
                placeholder="Short summary of the bug"
              />

              <Textarea
                label="Bug Description"
                rows={3}
                value={bugDesc}
                onChange={(e) => setBugDesc(e.target.value)}
                placeholder="What is failing? What conditions trigger the issue?"
              />

              <Textarea
                label="Exception Traceback / Failing Test Output (Optional)"
                rows={3}
                value={traceback}
                onChange={(e) => setTraceback(e.target.value)}
                placeholder="Paste stack trace or pytest failure log..."
              />

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <Input
                  label="Expected Behavior"
                  value={expectedBehavior}
                  onChange={(e) => setExpectedBehavior(e.target.value)}
                />
                <Input
                  label="Actual Behavior"
                  value={actualBehavior}
                  onChange={(e) => setActualBehavior(e.target.value)}
                />
              </div>

              <Input
                label="Target Affected File (Optional)"
                value={affectedFile}
                onChange={(e) => setAffectedFile(e.target.value)}
                placeholder="e.g. calculator/core.py"
              />

              <div className="flex justify-between pt-4 border-t border-google-border dark:border-dark-border">
                <Button variant="ghost" size="sm" onClick={() => setWizardStep(1)}>
                  Back
                </Button>
                <Button variant="primary" size="sm" onClick={() => setWizardStep(3)}>
                  Review Settings
                </Button>
              </div>
            </Card>
          )}

          {/* STEP 3: Review Execution Settings */}
          {wizardStep === 3 && (
            <Card className="p-6 max-w-2xl mx-auto space-y-5">
              <div>
                <h3 className="text-base font-semibold text-google-text dark:text-dark-text">Step 3: Review Execution Limits & Safety Rules</h3>
                <p className="text-xs text-google-subtext dark:text-dark-subtext mt-1">
                  The autonomous debugging engine enforces deterministic safety policies.
                </p>
              </div>

              <div className="space-y-3 bg-gray-50 dark:bg-dark-elevated p-4 rounded-xl border border-google-border dark:border-dark-border text-xs space-y-2">
                <div className="flex justify-between py-1 border-b border-gray-200 dark:border-gray-700">
                  <span className="text-google-subtext dark:text-dark-subtext">Max Patch & Test Attempts:</span>
                  <span className="font-semibold text-google-text dark:text-dark-text">Strictly 3 Attempts (Hard Stop)</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200 dark:border-gray-700">
                  <span className="text-google-subtext dark:text-dark-subtext">Sandbox Network Access:</span>
                  <span className="font-semibold text-google-green">Disabled (--network none)</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200 dark:border-gray-700">
                  <span className="text-google-subtext dark:text-dark-subtext">Sandbox Memory Limit:</span>
                  <span className="font-semibold text-google-text dark:text-dark-text">512 MB</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200 dark:border-gray-700">
                  <span className="text-google-subtext dark:text-dark-subtext">Test Execution Timeout:</span>
                  <span className="font-semibold text-google-text dark:text-dark-text">30 Seconds</span>
                </div>
                <div className="flex justify-between py-1">
                  <span className="text-google-subtext dark:text-dark-subtext">Automatic Rollback:</span>
                  <span className="font-semibold text-google-blue">Enabled (Pre-attempt snapshot)</span>
                </div>
              </div>

              <div className="flex justify-between pt-4 border-t border-google-border dark:border-dark-border">
                <Button variant="ghost" size="sm" onClick={() => setWizardStep(2)}>
                  Back
                </Button>
                <Button
                  variant="primary"
                  size="md"
                  onClick={handleLaunchJob}
                  loading={submitting}
                  icon={<PlayCircle className="w-4 h-4" />}
                >
                  Start Autonomous Debugging
                </Button>
              </div>
            </Card>
          )}
        </div>
      )}

      {/* VIEW: LIVE DEBUG WORKSPACE */}
      {activeTab === 'active_job' && (
        <div className="space-y-6">
          {!jobDetails ? (
            <Card className="p-8 text-center text-google-subtext space-y-3">
              <Terminal className="w-10 h-10 mx-auto text-google-subtext opacity-50" />
              <p className="text-sm">No active debugging job selected.</p>
              <Button variant="secondary" size="sm" onClick={() => setActiveTab('new_job')}>
                Start a New Job
              </Button>
            </Card>
          ) : (
            <div className="space-y-6">
              {/* Job Status Banner */}
              <Card className="p-5 flex flex-wrap items-center justify-between gap-4">
                <div>
                  <div className="flex items-center gap-2.5">
                    <h2 className="text-base font-semibold text-google-text dark:text-dark-text">
                      Job #{jobDetails.id.slice(0, 8)}
                    </h2>
                    <Badge
                      variant={
                        jobDetails.status === 'PASSED'
                          ? 'green'
                          : jobDetails.status === 'UNRESOLVED'
                          ? 'red'
                          : 'blue'
                      }
                    >
                      {jobDetails.status}
                    </Badge>
                  </div>
                  <div className="text-xs text-google-subtext dark:text-dark-subtext mt-1 flex items-center gap-3">
                    <span>Stage: <strong>{jobDetails.current_stage}</strong></span>
                    <span>•</span>
                    <span>Attempt: <strong>{jobDetails.current_attempt} / {jobDetails.max_attempts}</strong></span>
                  </div>
                </div>

                {jobDetails.failure_reason && (
                  <div className="text-xs text-google-yellow bg-amber-50 dark:bg-amber-950/30 p-2 rounded-lg border border-amber-200 dark:border-amber-800">
                    {jobDetails.failure_reason}
                  </div>
                )}
              </Card>

              {/* Main Workspace Layout: File Tree (left) + Diagnosis/Diff/Tests (right) */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                {/* Left Panel: Repository Explorer (4 cols) */}
                <div className="lg:col-span-4 space-y-4">
                  <Card className="p-4 h-[600px] flex flex-col space-y-3">
                    <div className="flex items-center justify-between pb-2 border-b border-google-border dark:border-dark-border">
                      <span className="text-xs font-semibold text-google-text dark:text-dark-text flex items-center gap-1.5">
                        <Folder className="w-4 h-4 text-google-subtext" />
                        Repository Explorer
                      </span>
                      <span className="text-[11px] text-google-subtext">{fileTree.length} files</span>
                    </div>

                    <div className="flex-1 overflow-y-auto space-y-1">
                      {fileTree.map((item) => (
                        <button
                          key={item.path}
                          onClick={() => handleSelectFile(item.path)}
                          className={`w-full text-left px-2.5 py-1.5 rounded-lg text-xs font-mono flex items-center gap-2 truncate transition-colors ${
                            selectedFile === item.path
                              ? 'bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue font-bold'
                              : 'text-google-subtext hover:bg-gray-100 dark:hover:bg-dark-elevated hover:text-google-text'
                          }`}
                        >
                          <FileCode className="w-3.5 h-3.5 flex-shrink-0" />
                          <span className="truncate">{item.path}</span>
                        </button>
                      ))}
                    </div>

                    {selectedFile && (
                      <div className="pt-2 border-t border-google-border dark:border-dark-border">
                        <div className="text-[11px] font-semibold text-google-subtext truncate mb-1">
                          Viewing: {selectedFile}
                        </div>
                        <pre className="text-[10px] p-2 bg-gray-50 dark:bg-dark-elevated rounded-lg font-mono max-h-36 overflow-y-auto whitespace-pre-wrap">
                          {fileContent}
                        </pre>
                      </div>
                    )}
                  </Card>
                </div>

                {/* Right Panel: Attempts & Patch Review (8 cols) */}
                <div className="lg:col-span-8 space-y-4">
                  {/* Attempts List */}
                  <div className="space-y-4">
                    {jobDetails.attempts.map((attempt: Attempt) => (
                      <Card key={attempt.id} className="p-5 space-y-4">
                        <div className="flex items-center justify-between pb-3 border-b border-google-border dark:border-dark-border">
                          <div className="flex items-center gap-2">
                            <span className="text-sm font-semibold text-google-text dark:text-dark-text">
                              Attempt {attempt.attempt_number} of 3
                            </span>
                            <Badge variant={attempt.status === 'PASSED' ? 'green' : 'red'}>
                              {attempt.status}
                            </Badge>
                          </div>
                        </div>

                        {/* Analyzer Diagnosis */}
                        {attempt.analysis_summary && (
                          <div className="space-y-1">
                            <div className="text-xs font-semibold text-google-subtext uppercase tracking-wider">
                              Root-Cause Diagnosis (Analyzer Agent)
                            </div>
                            <p className="text-xs text-google-text dark:text-dark-text bg-gray-50 dark:bg-dark-elevated p-3 rounded-xl leading-relaxed">
                              {attempt.analysis_summary}
                            </p>
                          </div>
                        )}

                        {/* Patch Unified Diff */}
                        {attempt.patch && (
                          <div className="space-y-2">
                            <div className="flex items-center justify-between">
                              <span className="text-xs font-semibold text-google-subtext uppercase tracking-wider">
                                Proposed Unified Diff (Coder Agent)
                              </span>
                              <Badge variant="blue">Hash: {attempt.patch.content_hash.slice(0, 8)}</Badge>
                            </div>

                            <pre className="p-3 bg-gray-900 text-gray-100 rounded-xl text-xs font-mono overflow-x-auto whitespace-pre-wrap leading-relaxed max-h-60">
                              {attempt.patch.diff}
                            </pre>

                            {/* Human Review Action Bar */}
                            <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
                              <div className="text-xs text-google-subtext">
                                Status: {attempt.patch.is_approved ? 'Approved by Developer' : 'Awaiting Review'}
                              </div>
                              <div className="flex items-center gap-2">
                                <Button
                                  variant="secondary"
                                  size="sm"
                                  onClick={() => handleRollbackWorkspace(attempt.patch!.id)}
                                  icon={<RotateCcw className="w-3.5 h-3.5" />}
                                >
                                  Rollback
                                </Button>
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  className="text-google-red"
                                  onClick={() => handleRejectPatch(attempt.patch!.id)}
                                  icon={<ThumbsDown className="w-3.5 h-3.5" />}
                                >
                                  Reject
                                </Button>
                                <Button
                                  variant="primary"
                                  size="sm"
                                  onClick={() => handleApprovePatch(attempt.patch!.id)}
                                  icon={<ThumbsUp className="w-3.5 h-3.5" />}
                                >
                                  Approve Patch
                                </Button>
                              </div>
                            </div>
                          </div>
                        )}

                        {/* Sandbox Test Run Outcome */}
                        {attempt.test_run && (
                          <div className="space-y-2 pt-2 border-t border-google-border dark:border-dark-border">
                            <div className="flex items-center justify-between text-xs">
                              <span className="font-semibold text-google-subtext uppercase tracking-wider">
                                Isolated Docker Test Execution
                              </span>
                              <Badge variant={attempt.test_run.passed ? 'green' : 'red'}>
                                {attempt.test_run.passed ? 'All Tests Passed' : `Exit Code ${attempt.test_run.exit_code}`}
                              </Badge>
                            </div>

                            {attempt.test_run.stdout && (
                              <pre className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl text-xs font-mono text-google-text dark:text-dark-text max-h-40 overflow-y-auto">
                                {attempt.test_run.stdout}
                              </pre>
                            )}

                            {attempt.test_run.stderr && (
                              <pre className="p-3 bg-red-50 dark:bg-red-950/20 text-google-red rounded-xl text-xs font-mono max-h-40 overflow-y-auto">
                                {attempt.test_run.stderr}
                              </pre>
                            )}
                          </div>
                        )}
                      </Card>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
