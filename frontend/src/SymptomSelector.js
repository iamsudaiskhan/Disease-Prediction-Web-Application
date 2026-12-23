import React, { useEffect, useState } from 'react';
import { Alert, Button, Card } from 'react-bootstrap';
import API from './api';

function SymptomSelector() {
  const [symptoms, setSymptoms] = useState([]);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  // The backend owns the symptom list, so the questions always match the model.
  useEffect(() => {
    fetch(`${API}/symptoms`)
      .then((res) => res.json())
      .then(setSymptoms)
      .catch(() => setError('Could not reach the backend.'));
  }, []);

  const submit = async (all) => {
    try {
      const res = await fetch(`${API}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({ symptoms: all }),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data.error || 'Please log in again.');
        return;
      }
      setResult(data);
      const history = JSON.parse(localStorage.getItem('history')) || [];
      history.push({ prediction: data.prediction, date: new Date() });
      localStorage.setItem('history', JSON.stringify(history));
    } catch {
      setError('Could not reach the backend.');
    }
  };

  const index = Object.keys(answers).length;
  const answer = (value) => {
    const all = { ...answers, [symptoms[index]]: value };
    setAnswers(all);
    if (index + 1 === symptoms.length) submit(all);
  };

  if (error) return <Alert variant="danger" className="mt-5 text-center">{error}</Alert>;
  if (result) {
    return (
      <Alert variant="info" className="mt-5 text-center">
        <h5>Most likely: <b>{result.prediction}</b></h5>
        <p>{result.suggestion}</p>
        {result.top.map((t) => (
          <div key={t.disease}>{t.disease}: {Math.round(t.probability * 100)}%</div>
        ))}
        <small>A class project, not medical advice.</small>
      </Alert>
    );
  }
  if (index >= symptoms.length) return <p className="mt-5 text-center">Loading...</p>;

  return (
    <Card className="mx-auto mt-5 p-4 shadow" style={{ maxWidth: '500px' }}>
      <h4 className="mb-3 text-center">Symptom {index + 1} of {symptoms.length}</h4>
      <p className="text-center fs-5">
        Do you have <strong>{symptoms[index].replace(/_/g, ' ')}</strong>?
      </p>
      <div className="d-flex justify-content-around mt-4">
        <Button variant="success" onClick={() => answer(1)}>Yes</Button>
        <Button variant="danger" onClick={() => answer(0)}>No</Button>
      </div>
    </Card>
  );
}

export default SymptomSelector;
