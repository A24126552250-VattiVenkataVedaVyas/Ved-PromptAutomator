import { Component } from 'react';
import type { ErrorInfo, ReactNode } from 'react';

interface Props {
  children: ReactNode;
}

interface State {
  failed: boolean;
}

/** Prevents a rendering error from blanking the whole application. */
export class ErrorBoundary extends Component<Props, State> {
  state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error('Unhandled UI error:', error, info.componentStack);
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div className="error-banner" role="alert" style={{ margin: '40px auto', maxWidth: 560 }}>
        <span>
          Something went wrong while displaying this page.{' '}
          <button className="secondary-btn" onClick={() => window.location.reload()}>
            Reload
          </button>
        </span>
      </div>
    );
  }
}
