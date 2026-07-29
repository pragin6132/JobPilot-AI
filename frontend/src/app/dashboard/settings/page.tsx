"use client";

import { User, Settings, Bot, Shield, LogOut, Check } from "lucide-react";
import { useState } from "react";

import { PageHeader } from "@/components/dashboard/page-header";
import { Avatar } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { toast } from "@/components/ui/toast";
import { AI_PROVIDERS } from "@/constants";
import { useAuthStore } from "@/store/auth-store";
import type { AIProviderName } from "@/types/ai";

export default function SettingsPage() {
  const user = useAuthStore((state) => state.user);
  const logout = useAuthStore((state) => state.logout);

  const [fullName, setFullName] = useState(user?.full_name || "");
  const [preferredModel, setPreferredModel] = useState<AIProviderName>("gemini");
  const [targetRole, setTargetRole] = useState("Software Engineer");
  const [preferredLocation, setPreferredLocation] = useState("Remote / Hybrid");

  const handleSaveProfile = (e: React.FormEvent) => {
    e.preventDefault();
    toast.success("Profile preferences updated!");
  };

  const handleSaveAI = (e: React.FormEvent) => {
    e.preventDefault();
    toast.success("AI Model preferences saved!");
  };

  return (
    <div>
      <PageHeader
        title="Settings & Preferences"
        description="Manage your user profile, AI models, and job search configurations."
      />

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Profile Card */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center gap-2">
              <User className="h-4 w-4 text-primary" /> Profile Information
            </CardTitle>
            <CardDescription>Your personal account details and auth provider.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="flex items-center gap-4 p-4 rounded-lg bg-muted/30 border border-border">
              <Avatar name={user?.full_name || "User"} src={user?.avatar_url} className="h-12 w-12 border border-primary/20" />
              <div>
                <h4 className="font-semibold text-sm">{user?.full_name || "User"}</h4>
                <p className="text-xs text-muted-foreground">{user?.email || "user@example.com"}</p>
                <div className="flex items-center gap-2 mt-1">
                  <Badge variant="secondary" className="text-[10px] capitalize">
                    {user?.auth_provider || "email"} Auth
                  </Badge>
                  {user?.is_verified && (
                    <Badge variant="success" className="text-[10px]">
                      Verified
                    </Badge>
                  )}
                </div>
              </div>
            </div>

            <form onSubmit={handleSaveProfile} className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label>Full Name</Label>
                  <Input value={fullName} onChange={(e) => setFullName(e.target.value)} />
                </div>
                <div className="space-y-2">
                  <Label>Email Address</Label>
                  <Input value={user?.email || ""} disabled className="bg-muted/50 cursor-not-allowed" />
                </div>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label>Target Role Title</Label>
                  <Input value={targetRole} onChange={(e) => setTargetRole(e.target.value)} />
                </div>
                <div className="space-y-2">
                  <Label>Preferred Location</Label>
                  <Input value={preferredLocation} onChange={(e) => setPreferredLocation(e.target.value)} />
                </div>
              </div>

              <Button type="submit" variant="gradient">
                <Check className="h-4 w-4 mr-1" /> Save Profile
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* AI & System Settings */}
        <div className="space-y-6 lg:col-span-1">
          {/* AI Settings Card */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-semibold flex items-center gap-2">
                <Bot className="h-4 w-4 text-accent-cyan" /> Default AI Configuration
              </CardTitle>
              <CardDescription>Set your preferred AI model engine.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Primary AI Model</Label>
                <Select value={preferredModel} onValueChange={(val) => setPreferredModel(val as AIProviderName)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {AI_PROVIDERS.map((p) => (
                      <SelectItem key={p.value} value={p.value}>
                        {p.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <Button variant="outline" className="w-full" onClick={handleSaveAI}>
                Save AI Preference
              </Button>
            </CardContent>
          </Card>

          {/* Account Security */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-semibold flex items-center gap-2">
                <Shield className="h-4 w-4 text-destructive" /> Account Actions
              </CardTitle>
            </CardHeader>
            <CardContent>
              <Button
                variant="outline"
                className="w-full text-destructive hover:bg-destructive/10 hover:text-destructive border-destructive/30"
                onClick={() => {
                  logout();
                  toast.success("Logged out successfully");
                }}
              >
                <LogOut className="h-4 w-4 mr-2" /> Sign Out
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
