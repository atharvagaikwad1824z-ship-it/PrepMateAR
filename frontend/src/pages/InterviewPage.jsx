
import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../services/api";

export default function InterviewPage() {
  const { interviewId } = useParams();
  const navigate = useNavigate();

  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answer, setAnswer] = useState("");
  const [evaluation, setEvaluation] = useState(null);
  const [skipped, setSkipped] = useState(false);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const questionStartTime = useRef(Date.now());

  const currentQuestion = questions[currentIndex];

  // Start interview and load questions
  useEffect(() => {
    const startInterview = async () => {
      try {
        setLoading(true);

        const response = await api.post(
          `/api/interviews/${interviewId}/start`
        );

        setQuestions(response.data.questions || []);
      } catch (err) {
        setError(
          err.response?.data?.detail || "Unable to start interview."
        );
      } finally {
        setLoading(false);
      }
    };

    startInterview();
  }, [interviewId]);

  // Reset answer and timer when question changes
  useEffect(() => {
    setAnswer("");
    setEvaluation(null);
    setSkipped(false);
    questionStartTime.current = Date.now();
  }, [currentIndex]);

  // Submit answer or skip question
  const handleSubmit = async (isSkipped = false) => {
    if (!isSkipped && !answer.trim()) {
      setError("Please enter your answer before submitting.");
      return;
    }

    try {
      setSubmitting(true);
      setError("");

      const timeTaken = Math.floor(
        (Date.now() - questionStartTime.current) / 1000
      );

      const answerResponse = await api.post(
        `/api/answers/question/${currentQuestion.id}`,
        {
          answer_text: isSkipped ? "" : answer,
          is_skipped: isSkipped,
          time_taken_seconds: timeTaken,
        }
      );

      if (isSkipped) {
        setSkipped(true);
      } else {
        const evaluationResponse = await api.post(
          `/api/evaluations/answer/${answerResponse.data.id}`
        );

        setEvaluation(evaluationResponse.data);
      }
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to submit answer."
      );
    } finally {
      setSubmitting(false);
    }
  };

  // Complete interview
  const handleComplete = async () => {
    try {
      setSubmitting(true);
      setError("");

      const response = await api.post(
        `/api/interviews/${interviewId}/complete`
      );

      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to complete interview."
      );
    } finally {
      setSubmitting(false);
    }
  };

  const handleNext = () => {
    if (currentIndex < questions.length - 1) {
      setCurrentIndex((prev) => prev + 1);
    } else {
      handleComplete();
    }
  };

  if (loading) {
    return <div className="dashboard-section">Loading interview...</div>;
  }

  if (error && questions.length === 0) {
    return (
      <div className="dashboard-section">
        <p className="form-error">{error}</p>
        <button onClick={() => navigate("/dashboard")}>
          Back to Dashboard
        </button>
      </div>
    );
  }

  // Final interview result
 
if (result) {
  return (
    <div className="dashboard-section interview-result-page">
      <div className="result-header">
        <h2>Interview Completed!</h2>
        <p>Your interview performance summary</p>
      </div>

      <div className="result-score-card">
        <span>Overall Score</span>
        <h1>{result.overall_score ?? 0}<small>/10</small></h1>
        <p>Questions Answered: {result.questions_answered}</p>
      </div>

      <div className="result-details">
        {result.strengths?.length > 0 && (
          <div className="card">
            <h3>Strengths</h3>
            <ul>
              {result.strengths.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </div>
        )}

        {result.weaknesses?.length > 0 && (
          <div className="card">
            <h3>Areas to Improve</h3>
            <ul>
              {result.weaknesses.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <button
        className="btn btn-primary"
        onClick={() => navigate("/dashboard")}
      >
        Back to Dashboard
      </button>
    </div>
  );
}


  if (!currentQuestion) {
    return (
      <div className="dashboard-section">
        <p>No questions available.</p>
      </div>
    );
  }

  return (
    <div className="dashboard-section interview-page">
      <h2>Mock Interview</h2>

      <p>
        Question {currentIndex + 1} of {questions.length}
      </p>

      <div className="interview-progress">
        <div
          style={{
            width: `${((currentIndex + 1) / questions.length) * 100}%`,
          }}
        />
      </div>

      <div className="card interview-question">
        <p>
          <strong>{currentQuestion.topic}</strong>
          {" · "}
          {currentQuestion.difficulty}
        </p>

        <h3>{currentQuestion.question_text}</h3>

        <label htmlFor="answer">Your Answer</label>

        <textarea
  id="answer"
  className="interview-answer-input"
  rows="7"
  value={answer}
  onChange={(e) => setAnswer(e.target.value)}
  placeholder="Type your answer here..."
  disabled={!!evaluation || skipped || submitting}
/>
        {error && <p className="form-error">{error}</p>}

        {!evaluation && !skipped && (
          <div className="interview-actions">
            <button
              className="btn btn-primary"
              onClick={() => handleSubmit(false)}
              disabled={submitting}
            >
              {submitting ? "Evaluating..." : "Submit Answer"}
            </button>

            <button
              className="btn"
              onClick={() => handleSubmit(true)}
              disabled={submitting}
            >
              Skip Question
            </button>
          </div>
        )}
      </div>

      {evaluation && (
        <div className="card evaluation-result">
          <h3>Answer Evaluation</h3>

          <h2>{evaluation.final_score}/10</h2>

          <p>{evaluation.detailed_feedback}</p>

          <h4>Score Breakdown</h4>
          <ul>
            <li>Correctness: {evaluation.correctness_score}/10</li>
            <li>Relevance: {evaluation.relevance_score}/10</li>
            <li>Completeness: {evaluation.completeness_score}/10</li>
            <li>Clarity: {evaluation.clarity_score}/10</li>
          </ul>

          <h4>Positive Aspects</h4>
          <ul>
            {(evaluation.positive_aspects || []).map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>

          <h4>Missing Concepts</h4>
          <ul>
            {(evaluation.missing_concepts || []).map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>

          <h4>Suggested Improvements</h4>
          <ul>
            {(evaluation.suggested_improvements || []).map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      {skipped && (
        <div className="card">
          <p>You skipped this question.</p>
        </div>
      )}

      {(evaluation || skipped) && (
        <button
          className="btn btn-primary"
          onClick={handleNext}
          disabled={submitting}
        >
          {currentIndex === questions.length - 1
            ? "Complete Interview"
            : "Next Question"}
        </button>
      )}
    </div>
  );
}
