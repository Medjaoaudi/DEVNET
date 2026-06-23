import { HttpClient, HttpHeaders, HttpParams } from "@angular/common/http";
import { Injectable } from "@angular/core";
import { Observable } from "rxjs";
import { RendezVous } from "../models/rendezvous.model";
import { AuthService } from "./auth.service";

@Injectable({ providedIn: "root" })
export class RendezVousService {
  private readonly apiUrl = "http://localhost:5000/api/rendezvous";

  constructor(
    private readonly http: HttpClient,
    private readonly authService: AuthService
  ) {}

  private authOptions(params?: HttpParams) {
    return {
      headers: new HttpHeaders({
        Authorization: `Bearer ${this.authService.getToken()}`,
      }),
      params,
    };
  }

  getAll(filters?: {
    date?: string;
    doctor?: string;
    status?: string;
    startDate?: string;
    endDate?: string;
  }): Observable<RendezVous[]> {
    let params = new HttpParams();
    if (filters?.date) params = params.set("date", filters.date);
    if (filters?.doctor) params = params.set("doctor", filters.doctor);
    if (filters?.status) params = params.set("status", filters.status);
    if (filters?.startDate) params = params.set("startDate", filters.startDate);
    if (filters?.endDate) params = params.set("endDate", filters.endDate);
    return this.http.get<RendezVous[]>(this.apiUrl, this.authOptions(params));
  }

  create(payload: RendezVous): Observable<RendezVous> {
    return this.http.post<RendezVous>(this.apiUrl, payload, this.authOptions());
  }

  update(id: string, payload: RendezVous): Observable<RendezVous> {
    return this.http.put<RendezVous>(`${this.apiUrl}/${id}`, payload, this.authOptions());
  }

  updateStatus(
    id: string,
    status: "planifie" | "confirme" | "termine" | "annule"
  ): Observable<RendezVous> {
    return this.http.patch<RendezVous>(
      `${this.apiUrl}/${id}/status`,
      { status },
      this.authOptions()
    );
  }

  delete(id: string): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(
      `${this.apiUrl}/${id}`,
      this.authOptions()
    );
  }

  getHistoryByPatient(patientId: string): Observable<RendezVous[]> {
    return this.http.get<RendezVous[]>(
      `${this.apiUrl}/history/${patientId}`,
      this.authOptions()
    );
  }
}
