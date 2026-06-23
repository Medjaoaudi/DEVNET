import { HttpClient } from "@angular/common/http";
import { Injectable } from "@angular/core";
import { Router } from "@angular/router";
import { Observable, tap } from "rxjs";

interface LoginResponse {
  token: string;
  user: { username: string; role: "secretaire" | "medecin" };
}

@Injectable({ providedIn: "root" })
export class AuthService {
  private readonly apiUrl = "http://localhost:5000/api/auth";

  constructor(
    private readonly http: HttpClient,
    private readonly router: Router
  ) {}

  login(username: string, password: string): Observable<LoginResponse> {
    return this.http
      .post<LoginResponse>(`${this.apiUrl}/login`, { username, password })
      .pipe(
        tap((response) => {
          localStorage.setItem("token", response.token);
          localStorage.setItem("user", JSON.stringify(response.user));
        })
      );
  }

  logout(): void {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    this.router.navigateByUrl("/login");
  }

  getToken(): string {
    return localStorage.getItem("token") || "";
  }

  isLoggedIn(): boolean {
    return !!this.getToken();
  }

  getRole(): string {
    const raw = localStorage.getItem("user");
    if (!raw) return "";
    return JSON.parse(raw).role || "";
  }
}
