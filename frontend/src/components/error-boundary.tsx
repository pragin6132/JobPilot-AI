"use client";

import { AlertTriangle } from "lucide-react";
import * as React from "react";

interface Props {
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends React.Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    // eslint-disable-next-line no-console
    console.error("[JobPilot AI] Unhandled UI error:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        this.props.fallback ?? (
          <div className="flex min-h-[240px] flex-col items-center justify-center gap-3 rounded-lg border border-border bg-card p-8 text-center">
            <AlertTriangle className="h-8 w-8 text-destructive" />
            <p className="font-medium">Something went wrong rendering this section.</p>
            <p className="text-sm text-muted-foreground">Try refreshing the page. If it persists, contact support.</p>
          </div>
        )
      );
    }
    return this.props.children;
  }
}
