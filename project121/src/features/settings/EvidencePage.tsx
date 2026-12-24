import { BackLink, SectionTitle } from '../../components/ui';
import { SOURCES } from '../../content/sources/sources';

export default function EvidencePage() {
  return (
    <div className="stack">
      <BackLink href="#/settings" label="Settings" />
      <h1>Evidence & Safety</h1>
      <div className="card stack-sm">
        <p style={{ margin: 0 }}>PROJECT 121 is educational planning software, not medical advice, diagnosis or treatment.</p>
        <ul style={{ margin: 0, paddingLeft: 18 }}>
          <li><strong>Height:</strong> posture work can help you stand tall; it does not lengthen bones. No exercise, food, stretch or supplement reopens closed growth plates. Growth concerns belong with a doctor.</li>
          <li><strong>Face:</strong> facial exercises and mewing have not been shown to reshape an adult jaw. Jaw pain, clicking with pain, locking or tooth pain → stop and see a dentist or doctor.</li>
          <li><strong>Training:</strong> start conservatively, stop sets with reps in reserve, and rest when unwell or injured. Stop immediately for chest pain, fainting, severe breathlessness, severe dizziness or heavy bleeding, and get urgent care (Saudi Arabia: 997 ambulance; 911 also works in many regions).</li>
          <li><strong>Recurring symptoms:</strong> anything recurring and unexplained (for example bleeding) should be assessed by a clinician, ideally before strenuous training.</li>
          <li><strong>Food:</strong> no calorie ceilings, extreme diets, dehydration or required supplements. Liver is high in vitamin A — occasional small portions only.</li>
          <li><strong>Sleep:</strong> most adults need 7–9 hours; the planner never shortens sleep to fit tasks.</li>
          <li><strong>Speech:</strong> pauses and hesitation are normal. If stammering troubles you, a speech and language therapist can help; the app doesn’t diagnose or score speech.</li>
        </ul>
      </div>
      <SectionTitle title="Sources" />
      <div className="card list">
        {SOURCES.map((s) => (
          <div key={s.id} className="list-item" style={{ alignItems: 'flex-start' }}>
            <div className="main">
              <a href={s.url} target="_blank" rel="noopener noreferrer" className="t">{s.title}</a>
              <div className="s">{s.publisher} · {s.date === 'n.d.' ? 'date not stated' : s.date} · {s.topic}</div>
              <p style={{ margin: '4px 0 0' }}>{s.claim}</p>
            </div>
          </div>
        ))}
      </div>
      <small className="faint">Links open online and are optional; everything you need to use the app is available offline.</small>
    </div>
  );
}
