import { HttpClient, HttpHeaders } from "@angular/common/http";
import { Injectable } from "@angular/core";
import { Observable } from "rxjs";
import { Patient } from "../models/patient.model";
import { AuthService } from "./auth.service";

@Injectable({ providedIn: "root" })
export class PatientService {
  private readonly apiUrl = "http://localhost:5000/api/patients";

  constructor(
    private readonly http: HttpClient,
    private readonly authService: AuthService
  ) {}

  private authOptions() {
    return {
      headers: new HttpHeaders({
        Authorization: `Bearer ${this.authService.getToken()}`,
      }),
    };
  }

  getAll(search = ""): Observable<Patient[]> {
    const suffix = search ? `?search=${encodeURIComponent(search)}` : "";
    return this.http.get<Patient[]>(`${this.apiUrl}${suffix}`, this.authOptions());
  }

  getById(id: string): Observable<Patient> {
    return this.http.get<Patient>(`${this.apiUrl}/${id}`, this.authOptions());
  }

  create(payload: Patient): Observable<Patient> {
    return this.http.post<Patient>(this.apiUrl, payload, this.authOptions());
  }

  update(id: string, payload: Patient): Observable<Patient> {
    return this.http.put<Patient>(`${this.apiUrl}/${id}`, payload, this.authOptions());
  }

  delete(id: string): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(
      `${this.apiUrl}/${id}`,
      this.authOptions()
    );
  }

  uploadPhoto(id: string, file: File): Observable<Patient> {
    const formData = new FormData();
    formData.append("photo", file);
    return this.http.patch<Patient>(
      `${this.apiUrl}/${id}/photo`,
      formData,
      this.authOptions()
    );
  }
}
