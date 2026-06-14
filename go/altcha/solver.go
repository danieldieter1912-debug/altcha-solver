package altcha

import (
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"runtime"
	"strconv"
	"sync"
	"sync/atomic"
	"time"
)

type Challenge struct {
	Algorithm string `json:"algorithm"`
	Challenge string `json:"challenge"`
	Salt      string `json:"salt"`
	Signature string `json:"signature"`
	MaxNumber int    `json:"maxnumber"`
}

type Solution struct {
	Algorithm string `json:"algorithm"`
	Challenge string `json:"challenge"`
	Number    int    `json:"number"`
	Salt      string `json:"salt"`
	Signature string `json:"signature"`
	Took      int64  `json:"took"`
}

func (s Solution) ToBase64() (string, error) {
	b, err := json.Marshal(s)
	if err != nil {
		return "", err
	}
	return base64.StdEncoding.EncodeToString(b), nil
}

func Solve(ch Challenge) (Solution, error) {
	return SolveWorkers(ch, runtime.NumCPU())
}

func SolveWorkers(ch Challenge, workers int) (Solution, error) {
	if ch.MaxNumber <= 0 {
		ch.MaxNumber = 100_000
	}
	if workers <= 0 {
		workers = runtime.NumCPU()
	}

	t0        := time.Now()
	var found    int64 = -1
	var foundNum int64 = -1
	var wg       sync.WaitGroup
	chunkSize := (ch.MaxNumber + workers) / workers

	for w := 0; w < workers; w++ {
		start := w * chunkSize
		end   := start + chunkSize
		if end > ch.MaxNumber {
			end = ch.MaxNumber
		}
		wg.Add(1)
		go func(start, end int) {
			defer wg.Done()
			prefix := []byte(ch.Salt)
			for n := start; n <= end; n++ {
				if atomic.LoadInt64(&found) >= 0 {
					return
				}
				h := sha256.New()
				h.Write(prefix)
				h.Write([]byte(strconv.Itoa(n)))
				if fmt.Sprintf("%x", h.Sum(nil)) == ch.Challenge {
					if atomic.CompareAndSwapInt64(&found, -1, int64(w)) {
						atomic.StoreInt64(&foundNum, int64(n))
					}
					return
				}
			}
		}(start, end)
	}
	wg.Wait()

	num := atomic.LoadInt64(&foundNum)
	if num < 0 {
		return Solution{}, fmt.Errorf("no solution found")
	}
	took := time.Since(t0).Milliseconds()
	if took < 1 {
		took = 1
	}
	return Solution{
		Algorithm: ch.Algorithm,
		Challenge: ch.Challenge,
		Number:    int(num),
		Salt:      ch.Salt,
		Signature: ch.Signature,
		Took:      took,
	}, nil
}

func Verify(sol Solution) bool {
	h := sha256.New()
	h.Write([]byte(sol.Salt))
	h.Write([]byte(strconv.Itoa(sol.Number)))
	return fmt.Sprintf("%x", h.Sum(nil)) == sol.Challenge
}
