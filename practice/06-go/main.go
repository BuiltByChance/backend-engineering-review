package main

import (
	"encoding/json"
	"log"
	"net/http"
	"sync"
	"time"
)

type Shelf struct {
	mu    sync.Mutex
	stock map[string]int
}

func (s *Shelf) handle(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	s.mu.Lock()
	n, found := s.stock[id]
	status := http.StatusOK
	if !found {
		status = http.StatusNotFound
	} else if r.Method == http.MethodPost {
		if n == 0 {
			status = http.StatusConflict
		} else {
			n--
			s.stock[id] = n
		}
	}
	s.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	if !found {
		_ = json.NewEncoder(w).Encode(map[string]string{"error": "unknown book"})
		return
	}
	_ = json.NewEncoder(w).Encode(map[string]int{"stock": n})
}

func routes() http.Handler {
	s := &Shelf{stock: map[string]int{"1": 2, "2": 0}}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /books/{id}", s.handle)
	mux.HandleFunc("POST /books/{id}/borrow", s.handle)
	return mux
}

func main() {
	server := http.Server{
		Addr:              "127.0.0.1:8386",
		Handler:           routes(),
		ReadHeaderTimeout: 4 * time.Second,
		WriteTimeout:      5 * time.Second,
	}
	log.Fatal(server.ListenAndServe())
}
