import { Component, lazy, Suspense, type ErrorInfo, type ReactNode } from 'react';
import { useAppState } from '../storage/store';
import { Layout } from './Layout';
import { useRoute } from './router';
import { TodayPage } from '../features/today/TodayPage';
import { Onboarding } from '../features/settings/Onboarding';

const TrainPage = lazy(() => import('../features/training/TrainPage'));
const SessionPlayer = lazy(() => import('../features/training/SessionPlayer'));
const ExerciseLibrary = lazy(() => import('../features/training/ExerciseLibrary'));
const ExerciseDetail = lazy(() => import('../features/training/ExerciseDetail'));
const ProgrammeView = lazy(() => import('../features/training/ProgrammeView'));
const GroomingPage = lazy(() => import('../features/training/GroomingPage'));
const LearnPage = lazy(() => import('../features/learn/LearnPage'));
const TrackPage = lazy(() => import('../features/learn/TrackPage'));
const LessonPlayer = lazy(() => import('../features/learn/LessonPlayer'));
const ReviewSession = lazy(() => import('../features/learn/ReviewSession'));
const PlanPage = lazy(() => import('../features/plan/PlanPage'));
const TasksPage = lazy(() => import('../features/plan/TasksPage'));
const ScheduleEditor = lazy(() => import('../features/plan/ScheduleEditor'));
const ChannelsPage = lazy(() => import('../features/plan/ChannelsPage'));
const WeekPreview = lazy(() => import('../features/plan/WeekPreview'));
const ProgressPage = lazy(() => import('../features/progress/ProgressPage'));
const DayDetail = lazy(() => import('../features/progress/DayDetail'));
const WeeklyReviewPage = lazy(() => import('../features/progress/WeeklyReviewPage'));
const ReferenceBoard = lazy(() => import('../features/progress/ReferenceBoard'));
const BodyJournal = lazy(() => import('../features/progress/BodyJournal'));
const FinalReview = lazy(() => import('../features/progress/FinalReview'));
const NutritionPage = lazy(() => import('../features/nutrition/NutritionPage'));
const SettingsPage = lazy(() => import('../features/settings/SettingsPage'));
const DataPage = lazy(() => import('../features/settings/DataPage'));
const EvidencePage = lazy(() => import('../features/settings/EvidencePage'));
const EveningReview = lazy(() => import('../features/today/EveningReview'));

class ErrorBoundary extends Component<{ children: ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) {
    return { error };
  }
  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error(error, info.componentStack);
  }
  render() {
    if (this.state.error) {
      return (
        <div className="card danger" role="alert">
          <h2>This screen hit a problem</h2>
          <p>Your saved data is unchanged. Go back to Today or reload.</p>
          <div className="row">
            <a className="btn" href="#/today" onClick={() => this.setState({ error: null })}>
              Today
            </a>
            <button type="button" className="btn" onClick={() => location.reload()}>
              Reload
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}

function Screen() {
  const { parts } = useRoute();
  const [a, b, c] = parts;
  switch (a) {
    case undefined:
    case 'today':
      if (b === 'review') return <EveningReview />;
      return <TodayPage />;
    case 'train':
      if (b === 'session') return <SessionPlayer />;
      if (b === 'library') return <ExerciseLibrary />;
      if (b === 'exercise' && c) return <ExerciseDetail id={c} />;
      if (b === 'programme') return <ProgrammeView />;
      if (b === 'grooming') return <GroomingPage />;
      return <TrainPage />;
    case 'learn':
      if (b === 'track' && c) return <TrackPage track={c} />;
      if (b === 'lesson' && c) return <LessonPlayer id={c} />;
      if (b === 'review') return <ReviewSession track={c} />;
      return <LearnPage />;
    case 'plan':
      if (b === 'tasks') return <TasksPage />;
      if (b === 'schedule') return <ScheduleEditor />;
      if (b === 'channels') return <ChannelsPage />;
      if (b === 'week') return <WeekPreview />;
      return <PlanPage />;
    case 'progress':
      if (b === 'day' && c) return <DayDetail date={c} />;
      if (b === 'review') return <WeeklyReviewPage week={c} />;
      if (b === 'references') return <ReferenceBoard />;
      if (b === 'body') return <BodyJournal />;
      if (b === 'final') return <FinalReview />;
      return <ProgressPage />;
    case 'nutrition':
      return <NutritionPage />;
    case 'settings':
      if (b === 'data') return <DataPage />;
      if (b === 'evidence') return <EvidencePage />;
      if (b === 'onboarding') return <Onboarding rerun />;
      return <SettingsPage />;
    default:
      return (
        <div className="card">
          <h2>Page not found</h2>
          <a className="btn" href="#/today">
            Go to Today
          </a>
        </div>
      );
  }
}

export function App() {
  const s = useAppState();
  const route = useRoute();
  if (!s.kv.settings.onboardingDone) return <Onboarding />;
  return (
    <Layout>
      <ErrorBoundary key={route.path}>
        <Suspense fallback={<p className="muted" role="status">Loading…</p>}>
          <Screen />
        </Suspense>
      </ErrorBoundary>
    </Layout>
  );
}
