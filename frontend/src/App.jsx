import { useCallback, useState, useContext } from 'react';
import axios from 'axios';
import './App.css';
import { LanguageContext } from './contexts/LanguageContext';
import { translate } from './i18n';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';


function App() {
  const { lang, setLang } = useContext(LanguageContext);
  const [cropType, setCropType] = useState('Tomato');
  const [location, setLocation] = useState({ lat: '', lon: '' });
  const [soilMoisture, setSoilMoisture] = useState('unknown');
  const [selectedFile, setSelectedFile] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [chatText, setChatText] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [loadingPredict, setLoadingPredict] = useState(false);
  const [loadingChat, setLoadingChat] = useState(false);
  const [toast, setToast] = useState(null);
  const [isSpeaking, setIsSpeaking] = useState(false);

  const notify = useCallback((type, message) => {
    setToast({ type, message });
    setTimeout(() => setToast(null), 4000);
  }, []);

  const handleGeolocate = () => {
    if (!navigator.geolocation) {
      notify('error', translate(lang, 'geolocation_unavailable'));
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLocation({
          lat: pos.coords.latitude.toFixed(4),
          lon: pos.coords.longitude.toFixed(4),
        });
        notify('info', translate(lang, 'location_detected'));
      },
      () => notify('error', translate(lang, 'location_error'))
    );
  };

  const handlePredict = async () => {
    if (!selectedFile) {
      notify('error', translate(lang, 'upload_error'));
      return;
    }
    setLoadingPredict(true);
    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('crop', cropType);
      if (location.lat) formData.append('latitude', location.lat);
      if (location.lon) formData.append('longitude', location.lon);

      const url = `${API_BASE_URL}/api/predict?lang=${encodeURIComponent(lang)}`;
      const { data } = await axios.post(url, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setPrediction(data);
      const assistantMsg = { role: 'assistant', text: data.explanation || data.label, timestamp: Date.now() };
      setChatHistory((prev) => [...prev, assistantMsg]);
      notify('success', translate(lang, 'prediction_success'));
      // Auto-speak prediction result
      if (data.explanation || data.label) {
        setTimeout(() => speakText(data.explanation || data.label, lang), 500);
      }
    } catch (error) {
      console.error(error);
      notify('error', error.response?.data?.detail ?? translate(lang, 'prediction_error'));
    } finally {
      setLoadingPredict(false);
    }
  };

  const handleChat = async () => {
    if (!chatText.trim()) return;
    setLoadingChat(true);
    const userMsg = { role: 'user', text: chatText, timestamp: Date.now() };
    setChatHistory((prev) => [...prev, userMsg]);
    try {
      const payload = {
        language: lang,
        crop_type: cropType,
        message: chatText,
        soil: { recent_moisture: soilMoisture },
        prediction: prediction
          ? {
              disease_name_en: prediction.label,
              disease_confidence: prediction.confidence,
            }
          : null,
      };
      const { data } = await axios.post(`${API_BASE_URL}/api/chat`, payload);
      const assistantMsg = { role: 'assistant', text: data.human_text || data.text, timestamp: Date.now() };
      setChatHistory((prev) => [...prev, assistantMsg]);
      setChatText('');
      // Auto-speak assistant response
      if (data.human_text || data.text) {
        setTimeout(() => speakText(data.human_text || data.text, lang), 500);
      }
    } catch (error) {
      console.error(error);
      notify('error', translate(lang, 'chat_error'));
    } finally {
      setLoadingChat(false);
    }
  };

  // Voice assistant functionality
  const getVoiceLanguage = (lang) => {
    const langMap = {
      'en': 'en-IN', // English (India)
      'hi': 'hi-IN', // Hindi (India)
      'kn': 'kn-IN', // Kannada (India)
    };
    return langMap[lang] || 'en-IN';
  };

  const speakText = useCallback((text, targetLang = lang) => {
    if (!('speechSynthesis' in window)) {
      notify('error', translate(lang, 'speech_error'));
      return;
    }

    // Stop any ongoing speech
    window.speechSynthesis.cancel();
    setIsSpeaking(true);

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = getVoiceLanguage(targetLang);
    utterance.rate = 0.9;
    utterance.pitch = 1;
    utterance.volume = 1;

    utterance.onend = () => {
      setIsSpeaking(false);
    };

    utterance.onerror = (error) => {
      console.error('Speech synthesis error:', error);
      setIsSpeaking(false);
      notify('error', translate(lang, 'voice_error'));
    };

    window.speechSynthesis.speak(utterance);
  }, [lang, notify]);

  const stopSpeaking = useCallback(() => {
    window.speechSynthesis.cancel();
    setIsSpeaking(false);
  }, []);

  return (
    <div className="min-h-screen bg-slate-100 pb-10">
      <div className="mx-auto max-w-6xl px-4 py-10">
        <header className="mb-8 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <p className="text-sm uppercase tracking-wide text-primary">CropGenius</p>
            <h1 className="text-3xl font-semibold text-slate-900">
              {translate(lang, 'title')}
            </h1>
            <p className="text-slate-600">
              {translate(lang, 'subtitle')}
            </p>
          </div>
          <div className="flex gap-2">
            {['en', 'kn', 'hi'].map((option) => (
              <button
                key={option}
                type="button"
                onClick={() => setLang(option)}
                className={`rounded-full border px-4 py-2 text-sm font-medium transition ${
                  lang === option
                    ? 'border-primary bg-primary text-white'
                    : 'border-slate-300 bg-white text-slate-700 hover:border-primary'
                }`}
              >
                {option === 'en' ? 'English' : option === 'kn' ? 'ಕನ್ನಡ' : 'हिन्दी'}
              </button>
            ))}
          </div>
        </header>

        <section className="grid gap-6 md:grid-cols-2">
          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-slate-900">{translate(lang, 'section1_title')}</h2>
            <p className="text-sm text-slate-500">
              {translate(lang, 'section1_desc')}
            </p>
            <div className="mt-4 space-y-4">
              <label className="flex w-full cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 p-6 text-center text-slate-500 hover:border-primary">
                <input
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
                />
                {selectedFile ? (
                  <span className="font-medium text-primary">{selectedFile.name}</span>
                ) : (
                  <span>{translate(lang, 'upload_label')}</span>
                )}
              </label>
              <div className="grid gap-3 md:grid-cols-2">
                <div>
                  <label className="text-sm text-slate-500">{translate(lang, 'crop_label')}</label>
                  <select
                    value={cropType}
                    onChange={(e) => setCropType(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
                  >
                    {['Tomato', 'Potato', 'Cotton', 'Maize', 'Paddy', 'Chilli'].map((crop) => (
                      <option key={crop}>{crop}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-sm text-slate-500">{translate(lang, 'soil_label')}</label>
                  <select
                    value={soilMoisture}
                    onChange={(e) => setSoilMoisture(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
                  >
                    <option value="unknown">{translate(lang, 'soil_unknown')}</option>
                    <option value="low">{translate(lang, 'soil_low')}</option>
                    <option value="optimal">{translate(lang, 'soil_optimal')}</option>
                    <option value="high">{translate(lang, 'soil_high')}</option>
                  </select>
                </div>
              </div>
              <div className="grid gap-3 md:grid-cols-2">
                <input
                  type="number"
                  placeholder={translate(lang, 'latitude_placeholder')}
                  value={location.lat}
                  onChange={(e) => setLocation((prev) => ({ ...prev, lat: e.target.value }))}
                  className="rounded-lg border border-slate-300 px-3 py-2"
                />
                <input
                  type="number"
                  placeholder={translate(lang, 'longitude_placeholder')}
                  value={location.lon}
                  onChange={(e) => setLocation((prev) => ({ ...prev, lon: e.target.value }))}
                  className="rounded-lg border border-slate-300 px-3 py-2"
                />
              </div>
              <div className="flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={handleGeolocate}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:border-primary"
                >
                  {translate(lang, 'geolocate_btn')}
                </button>
                <button
                  type="button"
                  onClick={handlePredict}
                  disabled={loadingPredict}
                  className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-70"
                >
                  {loadingPredict ? translate(lang, 'analyzing') : translate(lang, 'detect_btn')}
                </button>
              </div>
            </div>
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-slate-900">{translate(lang, 'section2_title')}</h2>
            {prediction ? (
              <div className="mt-4 space-y-4">
                <div className="flex items-center justify-between rounded-xl bg-slate-50 p-4">
                  <div>
                    <p className="text-sm text-slate-500">{translate(lang, 'disease_label')}</p>
                    <p className="text-lg font-semibold text-primary">{prediction.label}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-slate-500">{translate(lang, 'confidence_label')}</p>
                    <p className="text-lg font-semibold">{(prediction.confidence * 100).toFixed(1)}%</p>
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-semibold text-slate-700">{translate(lang, 'farmer_steps')}</p>
                    {prediction.explanation && (
                      <button
                        type="button"
                        onClick={() => isSpeaking ? stopSpeaking() : speakText(prediction.explanation, lang)}
                        className="rounded-lg border border-slate-300 px-3 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                        title={isSpeaking ? translate(lang, 'stop_speaking') : translate(lang, 'listen_btn')}
                      >
                        {isSpeaking ? '🔇 Stop' : '🔊 Listen'}
                      </button>
                    )}
                  </div>
                  <p className="mt-1 text-sm text-slate-600">
                    {prediction.explanation || translate(lang, 'treatment_pending')}
                  </p>
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-700">{translate(lang, 'treatment_steps')}</p>
                  {prediction.treatment_steps?.length ? (
                    <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-600">
                      {prediction.treatment_steps.map((step, idx) => (
                        <li key={idx}>{step}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="mt-2 text-sm text-slate-500">{translate(lang, 'no_treatment')}</p>
                  )}
                </div>
                <div className="rounded-xl border border-slate-200 p-3">
                  <p className="text-xs uppercase text-slate-500">{translate(lang, 'fertilizer_label')}</p>
                  <p className="text-sm text-slate-700">
                    {prediction.fertilizer_advice || 'Standard fertilizer recommended.'}
                  </p>
                </div>
                <p className="text-xs text-slate-500">
                  {translate(lang, 'safety_notes')}
                </p>
              </div>
            ) : (
              <p className="mt-4 text-sm text-slate-500">{translate(lang, 'no_scans')}</p>
            )}
          </div>
        </section>

        <section className="mt-6 rounded-2xl bg-white p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold text-slate-900">{translate(lang, 'section4_title')}</h2>
            {isSpeaking && (
              <button
                type="button"
                onClick={stopSpeaking}
                className="rounded-lg border border-rose-300 bg-rose-50 px-3 py-1 text-xs font-medium text-rose-700 hover:bg-rose-100"
              >
                {translate(lang, 'stop_voice_btn')}
              </button>
            )}
          </div>
          <div className="mt-4 h-56 space-y-3 overflow-y-auto rounded-xl border border-slate-100 p-3">
            {chatHistory.length === 0 && (
              <p className="text-sm text-slate-500">{translate(lang, 'assistant_placeholder')}</p>
            )}
            {chatHistory.map((msg, index) => (
              <div key={`${msg.timestamp}-${msg.role}-${index}`} className="space-y-1 rounded-lg bg-slate-50 px-3 py-2">
                <div className="flex items-center justify-between">
                  <p className="text-xs uppercase tracking-wide text-slate-400">
                    {msg.role === 'user' ? 'You' : 'Assistant'}
                  </p>
                  {msg.role === 'assistant' && msg.text && (
                    <button
                      type="button"
                      onClick={() => speakText(msg.text, lang)}
                      className="text-xs text-slate-500 hover:text-primary"
                      title={translate(lang, 'listen_btn')}
                    >
                      🔊
                    </button>
                  )}
                </div>
                <p className="text-sm text-slate-700">{msg.text}</p>
              </div>
            ))}
          </div>
          <div className="mt-3 flex gap-2">
            <input
              value={chatText}
              onChange={(e) => setChatText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !loadingChat && chatText.trim()) {
                  handleChat();
                }
              }}
              placeholder={translate(lang, 'assistant_placeholder')}
              className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
            <button
              type="button"
              onClick={handleChat}
              disabled={loadingChat}
              className="rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-70"
            >
              {loadingChat ? translate(lang, 'sending') : translate(lang, 'ask_btn')}
            </button>
          </div>
        </section>
      </div>

      {toast && (
        <div
          className={`fixed bottom-6 right-6 rounded-xl px-4 py-3 text-sm text-white shadow-xl ${
            toast.type === 'error'
              ? 'bg-rose-500'
              : toast.type === 'success'
                ? 'bg-primary'
                : 'bg-slate-800'
          }`}
        >
          {toast.message}
        </div>
      )}
    </div>
  );
}

export default App;
