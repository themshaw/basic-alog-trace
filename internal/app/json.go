package app

import (
	"bytes"
	"encoding/json"
)

// 保留 JSON 整数的原始精度，避免 int64 经 float64 中转后失真。
func decodeJSON(data []byte, out any) error {
	d := json.NewDecoder(bytes.NewReader(data))
	d.UseNumber()
	return d.Decode(out)
}
