package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestBorrow(t *testing.T) {
	h := routes()
	results := make(chan int, 20)
	for i := 0; i < 20; i++ {
		go func() {
			w := httptest.NewRecorder()
			h.ServeHTTP(w, httptest.NewRequest(http.MethodPost, "/books/1/borrow", nil))
			results <- w.Code
		}()
	}
	counts := map[int]int{}
	for i := 0; i < 20; i++ {
		counts[<-results]++
	}
	if counts[200] != 2 || counts[409] != 18 {
		t.Fatal(counts)
	}
	w := httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/books/1", nil))
	if w.Code != 200 || strings.TrimSpace(w.Body.String()) != `{"stock":0}` {
		t.Fatalf("status=%d body=%s", w.Code, w.Body.String())
	}
}

func TestMissing(t *testing.T) {
	w := httptest.NewRecorder()
	routes().ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/books/99", nil))
	if w.Code != 404 {
		t.Fatal(w.Code)
	}
}
