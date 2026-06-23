import { HttpClient, HttpHeaders } from "@angular/common/http";
import { Injectable } from "@angular/core";
import { Observable } from "rxjs";
import { AuthService } from "./auth.service";

export interface HolidayCheck {
  date: string;
  isHoliday: boolean;
  name: string | null;
  source: string;
}

export interface HolidayList {
  year: number;
  holidays: Array<{ date: string; name: string }>;
  source: string;
}

@Injectable({ providedIn: "root" })
export class HolidayService {
  private readonly apiUrl = "http://localhost:5000/api/holidays";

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

  checkHoliday(date: string): Observable<HolidayCheck> {
    return this.http.get<HolidayCheck>(
      `${this.apiUrl}/check?date=${date}`,
      this.authOptions()
    );
  }

  getHolidays(year: number): Observable<HolidayList> {
    return this.http.get<HolidayList>(`${this.apiUrl}/${year}`, this.authOptions());
  }
}
