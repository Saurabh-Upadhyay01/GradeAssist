import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Upload, 
  FileText, 
  Code2, 
  Sparkles, 
  Trash2, 
  Plus, 
  ArrowRight, 
  ArrowLeft,
  Check,
  AlertTriangle
} from 'lucide-react';
import api from '../services/api';
import ProgressTracker from '../components/ProgressTracker';
import Toast from '../components/Toast';

export default function NewEvaluation() {
  const navigate = useNavigate();

  // Wizard Step: 1 = Assignment, 2 = Submission, 3 = Rubric, 4 = Review & Run
  const [step, setStep] = useState(1);

  // Assignment details
  const [assignmentTitle, setAssignmentTitle] = useState('Unit 3: Ethical & Technical Analysis');
  const [assignmentType, setAssignmentType] = useState('written'); // 'written' | 'python'
  const [instructions, setInstructions] = useState('Analyze the problem thoroughly. Support your conclusions with clear arguments, logical structure, and concrete evidence.');
  const [studentId, setStudentId] = useState('Student #1042');

  // Submission Content
  const [inputMethod, setInputMethod] = useState('paste'); // 'paste' | 'upload'
  const [rawContent, setRawContent] = useState('');
  const [fileName, setFileName] = useState('');
  const [codeMeta, setCodeMeta] = useState(null);
  const [fileWarning, setFileWarning] = useState('');

  // Rubric
  const [criteria, setCriteria] = useState([
    { criterion_name: 'Thesis & Argument Clarity', description: 'Clear thesis, logical progression.', max_marks: 25.0 },
    { criterion_name: 'Evidence & Analysis', description: 'Supporting examples, deep subject knowledge.', max_marks: 30.0 },
    { criterion_name: 'Organization & Structure', description: 'Smooth transitions, clear paragraph focus.', max_marks: 25.0 },
    { criterion_name: 'Grammar & Style', description: 'Grammatical precision and academic vocabulary.', max_marks: 20.0 }
  ]);

  // Execution states
  const [samples, setSamples] = useState(null);
  const [availableModels, setAvailableModels] = useState(['openai/gpt-oss-120b', 'qwen/qwen3.8-27b', 'openai/gpt-oss-20b']);
  const [selectedModel, setSelectedModel] = useState('openai/gpt-oss-120b');
  const [isDemo, setIsDemo] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [activeAgentStep, setActiveAgentStep] = useState(0);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    loadSamples();
    loadHealth();
  }, []);

  const loadHealth = async () => {
    try {
      const res = await api.getHealth();
      if (res.data?.available_models && res.data.available_models.length > 0) {
        setAvailableModels(res.data.available_models);
        setSelectedModel(res.data.default_model || res.data.available_models[0]);
      }
    } catch (e) {
      console.error('Failed to load models list', e);
    }
  };

  const loadSamples = async () => {
    try {
      const res = await api.getSamples();
      setSamples(res.data);
    } catch (e) {
      console.error(e);
    }
  };

  const handleApplyPreset = (presetName) => {
    if (samples?.rubrics?.[presetName]) {
      setCriteria(samples.rubrics[presetName]);
      setToast({ type: 'info', message: `Applied "${presetName}" rubric template.` });
    }
  };

  const handleLoadSampleSubmission = () => {
    if (!samples?.submissions) return;
    const sample = samples.submissions[assignmentType] || samples.submissions.written;
    setAssignmentTitle(sample.title);
    setInstructions(sample.instructions);
    setRawContent(sample.content);
    setFileName(`sample_${assignmentType}.${assignmentType === 'python' ? 'py' : 'txt'}`);
    setToast({ type: 'success', message: `Loaded sample ${assignmentType} submission.` });
    
    if (assignmentType === 'python') {
      validateCodeAst(sample.content);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    try {
      const res = await api.uploadSubmissionFile(file);
      setFileName(res.data.file_name);
      setRawContent(res.data.extracted_text);
      setAssignmentType(res.data.submission_type);
      if (res.data.warning) setFileWarning(res.data.warning);
      if (res.data.static_analysis) setCodeMeta(res.data.static_analysis);

      setToast({ type: 'success', message: `Extracted content from ${file.name}.` });
    } catch (err) {
      setToast({ type: 'error', message: err.response?.data?.detail || 'Failed to parse file.' });
    }
  };

  const validateCodeAst = async (code) => {
    try {
      const res = await api.validateCode(code);
      setCodeMeta(res.data);
    } catch (e) {
      console.error(e);
    }
  };

  const handleContentChange = (val) => {
    setRawContent(val);
    if (assignmentType === 'python' && val.trim()) {
      validateCodeAst(val);
    }
  };

  // Rubric manipulation
  const addCriterion = () => {
    setCriteria([...criteria, { criterion_name: `Criterion ${criteria.length + 1}`, description: '', max_marks: 10.0 }]);
  };

  const updateCriterion = (idx, field, val) => {
    const copy = [...criteria];
    copy[idx][field] = field === 'max_marks' ? parseFloat(val) || 0 : val;
    setCriteria(copy);
  };

  const removeCriterion = (idx) => {
    if (criteria.length <= 1) return;
    setCriteria(criteria.filter((_, i) => i !== idx));
  };

  const totalRubricMarks = criteria.reduce((sum, c) => sum + (c.max_marks || 0), 0);

  // Start Evaluation
  const handleStartEvaluation = async () => {
    if (!rawContent.trim() || criteria.length === 0 || totalRubricMarks <= 0) {
      setToast({ type: 'error', message: 'Please ensure submission text is present and rubric has positive marks.' });
      return;
    }

    try {
      setIsRunning(true);
      setActiveAgentStep(0);

      // Simulate agent progress steps visual feedback
      const timer = setInterval(() => {
        setActiveAgentStep(prev => (prev < 6 ? prev + 1 : prev));
      }, 700);

      const payload = {
        assignment_title: assignmentTitle,
        assignment_instructions: instructions,
        assignment_type: assignmentType,
        student_identifier: studentId || 'Anonymous Student',
        raw_content: rawContent,
        file_name: fileName,
        rubric_name: `${assignmentTitle} Rubric`,
        rubric_criteria: criteria,
        model_name: selectedModel,
        is_demo: isDemo
      };

      const res = await api.createEvaluation(payload);
      clearInterval(timer);
      setIsRunning(false);

      navigate(`/results?id=${res.data.id}`);
    } catch (err) {
      setIsRunning(false);
      setToast({ type: 'error', message: err.response?.data?.detail || 'Evaluation failed.' });
    }
  };

  return (
    <div style={{ maxWidth: '1000px', margin: '0 auto' }}>
      {toast && <Toast type={toast.type} message={toast.message} onClose={() => setToast(null)} />}

      {/* Wizard Step Navigation */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '24px' }}>
        <div>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>Create New Evaluation</h2>
          <p style={{ fontSize: '0.9rem' }}>Follow the 4-step wizard to configure the assignment, submission, rubric, and launch multi-agent grading.</p>
        </div>

        <div style={{ display: 'flex', gap: '8px' }}>
          {[1, 2, 3, 4].map((s) => (
            <div
              key={s}
              onClick={() => !isRunning && setStep(s)}
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '0.85rem',
                fontWeight: 700,
                cursor: isRunning ? 'not-allowed' : 'pointer',
                background: step === s ? 'var(--primary-accent)' : step > s ? '#16A34A' : '#E2E8F0',
                color: step === s || step > s ? '#FFFFFF' : '#64748B'
              }}
            >
              {step > s ? <Check size={16} /> : s}
            </div>
          ))}
        </div>
      </div>

      {/* Step 1: Assignment Details */}
      {step === 1 && (
        <div className="card">
          <h3 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '16px' }}>Step 1: Assignment Details</h3>
          
          <div className="form-group">
            <label className="form-label">Assignment Title *</label>
            <input
              type="text"
              className="form-input"
              value={assignmentTitle}
              onChange={(e) => setAssignmentTitle(e.target.value)}
              placeholder="e.g. Midterm Essay on Algorithmic Ethics"
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '18px' }}>
            <div>
              <label className="form-label">Assignment Type *</label>
              <div style={{ display: 'flex', gap: '12px' }}>
                <button
                  type="button"
                  onClick={() => setAssignmentType('written')}
                  className={`btn ${assignmentType === 'written' ? 'btn-primary' : 'btn-secondary'}`}
                  style={{ flex: 1 }}
                >
                  <FileText size={16} />
                  <span>Written Prose</span>
                </button>
                <button
                  type="button"
                  onClick={() => setAssignmentType('python')}
                  className={`btn ${assignmentType === 'python' ? 'btn-primary' : 'btn-secondary'}`}
                  style={{ flex: 1 }}
                >
                  <Code2 size={16} />
                  <span>Python Code</span>
                </button>
              </div>
            </div>

            <div>
              <label className="form-label">Student Identifier / Name</label>
              <input
                type="text"
                className="form-input"
                value={studentId}
                onChange={(e) => setStudentId(e.target.value)}
                placeholder="e.g. Jordan Lee or Anonymous"
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Assignment Prompt & Instructions</label>
            <textarea
              className="form-textarea"
              value={instructions}
              onChange={(e) => setInstructions(e.target.value)}
              placeholder="Specify the prompt, questions, or requirements given to the students."
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '20px' }}>
            <button onClick={() => setStep(2)} className="btn btn-primary">
              <span>Next: Student Submission</span>
              <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Step 2: Student Submission */}
      {step === 2 && (
        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <h3 style={{ fontSize: '1.15rem', fontWeight: 700 }}>Step 2: Student Submission</h3>
            <button onClick={handleLoadSampleSubmission} className="btn btn-secondary" style={{ fontSize: '0.825rem' }}>
              <Sparkles size={14} color="#2563EB" />
              <span>Load Sample {assignmentType === 'python' ? 'Code' : 'Essay'}</span>
            </button>
          </div>

          <div style={{ display: 'flex', gap: '12px', marginBottom: '18px' }}>
            <label className="btn btn-secondary" style={{ cursor: 'pointer' }}>
              <Upload size={16} />
              <span>Upload Document (PDF / TXT / PY)</span>
              <input type="file" accept=".pdf,.txt,.py,.md" onChange={handleFileUpload} style={{ display: 'none' }} />
            </label>
            {fileName && (
              <span className="badge badge-pending" style={{ alignSelf: 'center' }}>
                Loaded: {fileName}
              </span>
            )}
          </div>

          {fileWarning && (
            <div style={{ background: '#FFFBEB', border: '1px solid #FCD34D', padding: '10px 14px', borderRadius: '8px', marginBottom: '16px', fontSize: '0.85rem', color: '#B45309' }}>
              <AlertTriangle size={16} style={{ display: 'inline', marginRight: '6px' }} />
              {fileWarning}
            </div>
          )}

          {assignmentType === 'python' && codeMeta && (
            <div style={{ background: '#EFF6FF', border: '1px solid #BFDBFE', padding: '10px 14px', borderRadius: '8px', marginBottom: '16px', fontSize: '0.85rem', color: '#1E40AF' }}>
              <strong>🛡️ Static Code Analysis: </strong> 
              {codeMeta.valid_syntax ? (
                <span>Valid Python syntax ({codeMeta.line_count} lines). Functions: <code>{codeMeta.functions.join(', ') || 'None'}</code>. Classes: <code>{codeMeta.classes.join(', ') || 'None'}</code>. <em>(Untrusted code is never executed)</em></span>
              ) : (
                <span style={{ color: '#DC2626' }}>{codeMeta.error}</span>
              )}
            </div>
          )}

          <div className="form-group">
            <label className="form-label">Submission Content (Paste or Review Text) *</label>
            <textarea
              className="form-textarea"
              style={{ minHeight: '260px', fontFamily: assignmentType === 'python' ? 'var(--font-mono)' : 'inherit', fontSize: '0.9rem' }}
              value={rawContent}
              onChange={(e) => handleContentChange(e.target.value)}
              placeholder="Paste student submission text or Python code here..."
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '20px' }}>
            <button onClick={() => setStep(1)} className="btn btn-secondary">
              <ArrowLeft size={16} />
              <span>Back</span>
            </button>
            <button onClick={() => setStep(3)} className="btn btn-primary" disabled={!rawContent.trim()}>
              <span>Next: Rubric Builder</span>
              <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Step 3: Rubric Builder */}
      {step === 3 && (
        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <div>
              <h3 style={{ fontSize: '1.15rem', fontWeight: 700 }}>Step 3: Rubric Builder</h3>
              <p style={{ fontSize: '0.85rem' }}>Define evaluation criteria. The AI agents evaluate strictly against these criteria.</p>
            </div>

            {samples?.rubrics && (
              <select
                className="form-select"
                style={{ width: 'auto' }}
                onChange={(e) => e.target.value && handleApplyPreset(e.target.value)}
                defaultValue=""
              >
                <option value="" disabled>Load Standard Template...</option>
                {Object.keys(samples.rubrics).map((rKey) => (
                  <option key={rKey} value={rKey}>{rKey}</option>
                ))}
              </select>
            )}
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginBottom: '20px' }}>
            {criteria.map((c, idx) => (
              <div key={idx} style={{ background: '#F8FAFC', border: '1px solid var(--border-light)', padding: '16px', borderRadius: '8px' }}>
                <div style={{ display: 'grid', gridTemplateColumns: '3fr 1fr auto', gap: '12px', alignItems: 'center', marginBottom: '8px' }}>
                  <input
                    type="text"
                    className="form-input"
                    value={c.criterion_name}
                    onChange={(e) => updateCriterion(idx, 'criterion_name', e.target.value)}
                    placeholder={`Criterion #${idx + 1} Name`}
                  />
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <input
                      type="number"
                      step="0.5"
                      min="1"
                      className="form-input"
                      value={c.max_marks}
                      onChange={(e) => updateCriterion(idx, 'max_marks', e.target.value)}
                    />
                    <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>pts</span>
                  </div>
                  {criteria.length > 1 && (
                    <button
                      onClick={() => removeCriterion(idx)}
                      style={{ background: 'none', border: 'none', color: '#DC2626', cursor: 'pointer', padding: '6px' }}
                      title="Remove Criterion"
                    >
                      <Trash2 size={18} />
                    </button>
                  )}
                </div>
                <input
                  type="text"
                  className="form-input"
                  style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}
                  value={c.description}
                  onChange={(e) => updateCriterion(idx, 'description', e.target.value)}
                  placeholder="Expectations: What constitutes full, partial, or minimal credit?"
                />
              </div>
            ))}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderTop: '1px solid var(--border-light)', paddingTop: '16px' }}>
            <button onClick={addCriterion} className="btn btn-secondary" style={{ fontSize: '0.85rem' }}>
              <Plus size={16} />
              <span>Add Another Criterion</span>
            </button>

            <div style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
              Total Rubric Marks: <span style={{ color: '#2563EB' }}>{totalRubricMarks.toFixed(1)} pts</span>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '24px' }}>
            <button onClick={() => setStep(2)} className="btn btn-secondary">
              <ArrowLeft size={16} />
              <span>Back</span>
            </button>
            <button onClick={() => setStep(4)} className="btn btn-primary" disabled={totalRubricMarks <= 0}>
              <span>Next: Review & Start</span>
              <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Step 4: Review & Run */}
      {step === 4 && (
        <div className="card">
          <h3 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '16px' }}>Step 4: Review Configuration & Launch</h3>

          <div style={{ background: '#F8FAFC', border: '1px solid var(--border-light)', padding: '18px', borderRadius: '8px', marginBottom: '24px' }}>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '14px' }}>
              <div>
                <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Assignment</div>
                <div style={{ fontWeight: 600 }}>{assignmentTitle}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Student</div>
                <div style={{ fontWeight: 600 }}>{studentId || 'Anonymous'}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Type</div>
                <div style={{ fontWeight: 600, textTransform: 'capitalize' }}>{assignmentType}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Total Criteria</div>
                <div style={{ fontWeight: 600 }}>{criteria.length} criteria ({totalRubricMarks.toFixed(1)} pts)</div>
              </div>
            </div>
          </div>

          {/* Engine & Options */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '24px' }}>
            <div className="form-group">
              <label className="form-label">LLM Model</label>
              <select
                className="form-select"
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
              >
                {availableModels.map((m) => (
                  <option key={m} value={m}>{m} {m === 'openai/gpt-oss-120b' ? '(Recommended)' : ''}</option>
                ))}
              </select>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', paddingTop: '28px' }}>
              <input
                type="checkbox"
                id="demo_cb"
                checked={isDemo}
                onChange={(e) => setIsDemo(e.target.checked)}
                style={{ width: '18px', height: '18px', accentColor: '#2563EB' }}
              />
              <label htmlFor="demo_cb" style={{ fontSize: '0.9rem', fontWeight: 600, cursor: 'pointer' }}>
                Run in Demo Mode (deterministic realistic evaluation)
              </label>
            </div>
          </div>

          {/* Live Progress Tracker during execution */}
          {isRunning && (
            <ProgressTracker activeStep={activeAgentStep} isComplete={false} />
          )}

          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '20px' }}>
            <button onClick={() => setStep(3)} className="btn btn-secondary" disabled={isRunning}>
              <ArrowLeft size={16} />
              <span>Back</span>
            </button>
            <button
              onClick={handleStartEvaluation}
              className="btn btn-primary"
              style={{ padding: '12px 28px', fontSize: '1rem' }}
              disabled={isRunning}
            >
              <Sparkles size={18} />
              <span>{isRunning ? 'Evaluating with LangGraph...' : 'Launch AI Evaluation'}</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
