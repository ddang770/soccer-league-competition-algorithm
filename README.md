# Soccer League Competition (SLC) – Giải hệ phương trình phi tuyến

Project Python triển khai thuật toán **Soccer League Competition (SLC)** dựa trên bài báo:

> Naser Moosavian & Babak Kasaee Roodsari (2014),  
> “Soccer League Competition Algorithm, a New Method for Solving Systems of Nonlinear Equations”,  
> *International Journal of Intelligence Science*, 4, 7–16.  
> DOI: https://doi.org/10.4236/ijis.2014.41002

Tài liệu này dành cho người mới bắt đầu, chưa biết thuật toán SLC.

---

## 1. Trước hết: chúng ta đang giải bài toán gì?

Hãy tưởng tượng bạn có một hệ gồm nhiều phương trình và cần tìm các giá trị của các biến sao cho **tất cả phương trình đều bằng 0**.

Ví dụ:

$$
\begin{cases}
x_1^2+x_2^2-1=0\\
x_1-x_2=0
\end{cases}
$$

Ta cần tìm hai số $x_1$ và $x_2$ thỏa mãn đồng thời cả hai phương trình.

Một nghiệm chính xác của ví dụ này là:

$$
x_1=x_2=\frac{1}{\sqrt{2}}
$$

Thay vào hai phương trình, kết quả đều bằng 0.

Với hệ phương trình phức tạp, việc tìm nghiệm có thể khó. Bài báo năm 2014 đề xuất dùng một thuật toán tối ưu hóa lấy cảm hứng từ cách các đội bóng thi đấu trong một giải vô địch: **Soccer League Competition (SLC)**.

## 2. Ý tưởng SLC bằng một ví dụ bóng đá

Hãy tưởng tượng có 3 đội bóng tham gia một giải đấu.

- Mỗi đội có các cầu thủ chính và cầu thủ dự bị.
- Mỗi cầu thủ đại diện cho một lời giải thử nghiệm của bài toán.
- Một cầu thủ có phong độ càng tốt thì lời giải mà cầu thủ đó đại diện càng tốt.
- Mỗi đội có một cầu thủ xuất sắc nhất, gọi là **Star Player (SP)**.
- Toàn giải có một cầu thủ tốt nhất, gọi là **Super Star Player (SSP)**.

Trong bài toán tối thiểu hóa, “phong độ” được đánh giá bằng giá trị hàm mục tiêu. Giá trị càng nhỏ thì cầu thủ càng mạnh.

Thuật toán tổ chức các trận đấu. Sau mỗi trận, cầu thủ của đội thắng và đội thua điều chỉnh lời giải theo những cách khác nhau. Qua nhiều trận và nhiều mùa giải, thuật toán hy vọng tìm được lời giải ngày càng tốt.

### Bảng đối chiếu bóng đá và thuật toán

| Trong bóng đá | Trong SLC |
|---|---|
| Giải đấu (League) | Toàn bộ quần thể lời giải |
| Đội bóng (Team) | Một nhóm các lời giải |
| Cầu thủ (Player) | Một vector nghiệm |
| Cầu thủ chính (Fixed Player – FP) | Lời giải thuộc nhóm chính của đội |
| Cầu thủ dự bị (Substitute – S) | Lời giải thuộc nhóm dự bị |
| Cầu thủ xuất sắc nhất đội (SP) | Lời giải tốt nhất trong nhóm cầu thủ chính của đội |
| Siêu sao toàn giải (SSP) | Lời giải tốt nhất toàn bộ giải đấu |
| Phong độ / sức mạnh | Chất lượng lời giải, tính từ hàm mục tiêu |
| Trận đấu | Một lần so tài giữa hai đội |
| Mùa giải (Season) | Một vòng tổ chức các trận giữa các đội |

## 3. Chuyển hệ phương trình thành bài toán tối ưu

Đây là bước toán học quan trọng nhất.

Giả sử cần giải hệ $n$ phương trình:

$$
\begin{cases}
f_1(x_1,\ldots,x_n)=0\\
f_2(x_1,\ldots,x_n)=0\\
\vdots\\
f_n(x_1,\ldots,x_n)=0
\end{cases}
$$

Bài báo chuyển hệ phương trình thành bài toán tối thiểu hóa hàm:

$$
\boxed{F(x)=\sum_{i=1}^{n}f_i(x)^2}
$$

Trong đó:

- $x=(x_1,x_2,\ldots,x_n)$ là vector chứa các biến cần tìm.
- $f_i(x)$ là vế trái của phương trình thứ $i$.
- Bình phương từng phương trình giúp các sai lệch âm và dương không triệt tiêu nhau.
- Cộng tất cả bình phương để tạo thành một con số đánh giá toàn bộ nghiệm.

**Mục tiêu của SLC là tìm vector $x$ làm cho $F(x)$ nhỏ nhất.**

Nếu tìm được $F(x)=0$, tất cả phương trình đều được thỏa mãn chính xác. Trong tính toán máy tính, ta thường chấp nhận nghiệm gần đúng nếu $F(x)$ nhỏ hơn một ngưỡng, ví dụ $10^{-10}$.

### Ví dụ tính hàm mục tiêu

Với hệ:

$$
\begin{cases}
f_1(x_1,x_2)=x_1^2+x_2^2-1\\
f_2(x_1,x_2)=x_1-x_2
\end{cases}
$$

Hàm mục tiêu là:

$$
F(x_1,x_2)=
(x_1^2+x_2^2-1)^2+(x_1-x_2)^2
$$

Thử một vector $x=(1,0)$:

$$
F(1,0)=(1+0-1)^2+(1-0)^2=1
$$

Thử vector $x=(0.7071,0.7071)$, giá trị $F(x)$ sẽ gần bằng 0. Vector thứ hai là lời giải tốt hơn.

Trong source code, việc tính toán này nằm trong `problems/base_problem.py` và các hàm hệ phương trình trong `problems/nonlinear_systems.py`.

## 4. Các thành phần của một đội bóng

### 4.1. Player – Cầu thủ

Một Player lưu hai thông tin chính:

- `position`: vector nghiệm, ví dụ `[0.7, 0.7]`.
- `cost`: giá trị hàm mục tiêu tại vector nghiệm đó.

Ví dụ:

```python
position = [0.7, 0.7]
cost = F(position)
```

Nếu `cost` nhỏ, cầu thủ đó có lời giải tốt.

### 4.2. Fixed Player – Cầu thủ chính

Đây là nhóm cầu thủ chính của đội. Họ tham gia cơ chế học hỏi từ những lời giải tốt của đội mình và toàn giải.

Theo mô hình cơ bản trong bài báo, mỗi đội có 11 cầu thủ chính.

### 4.3. Substitute – Cầu thủ dự bị

Cầu thủ dự bị cũng là các vector nghiệm. Họ có cơ hội cải thiện để trở thành cầu thủ chính.

### 4.4. Star Player (SP)

SP là cầu thủ có kết quả tốt nhất trong nhóm cầu thủ chính của một đội.

Nói đơn giản: **SP là lời giải tốt nhất của đội đó**.

### 4.5. Super Star Player (SSP)

SSP là lời giải tốt nhất trong toàn bộ giải đấu.

Đây là lời giải tốt nhất mà thuật toán đã tìm thấy tính đến thời điểm hiện tại.

## 5. Cách đánh giá sức mạnh đội bóng

Bài báo định nghĩa sức mạnh của một cầu thủ bằng nghịch đảo giá trị hàm mục tiêu:

$$
PP(i,j)=\frac{1}{cost(i,j)}
$$

Sức mạnh đội bóng là trung bình sức mạnh của tất cả cầu thủ trong đội:

$$
TP(i)=\frac{1}{nPlayer}
\sum_{j=1}^{nPlayer}PP(i,j)
$$

Trong đó:

- `PP`: sức mạnh của một cầu thủ.
- `TP`: sức mạnh của đội.
- `nPlayer`: tổng số cầu thủ chính và dự bị.

Như vậy, đội có sức mạnh lớn hơn sẽ có xác suất thắng cao hơn.

Với hai đội $i$ và $k$:

$$
P(i\ thắng)=\frac{TP(i)}{TP(i)+TP(k)}
$$

$$
P(k\ thắng)=\frac{TP(k)}{TP(i)+TP(k)}
$$

Hai xác suất cộng lại bằng 1.

**Lưu ý:** Trong code, mẫu số được bảo vệ bằng một epsilon rất nhỏ để tránh chia cho 0 nếu tìm được nghiệm có `cost = 0`.

## 6. Bốn toán tử quan trọng của SLC

Đây là phần cốt lõi của thuật toán. Sau mỗi trận đấu, đội thắng và đội thua áp dụng các chiến lược khác nhau để cải thiện lời giải.

### 6.1. Imitation Operator – Toán tử bắt chước

**Ý tưởng:** Cầu thủ chính của đội thắng học theo hai người chơi giỏi:

- SP: cầu thủ giỏi nhất đội mình.
- SSP: cầu thủ giỏi nhất toàn giải.

Nói cách khác, một lời giải tốt sẽ được điều chỉnh theo hướng những lời giải tốt hơn.

Bài báo đưa ra hai bước di chuyển:

$$
FP'=\mu_1FP+\tau_1(SSP-FP)+\tau_2(SP-FP)
$$

Nếu kết quả mới tốt hơn kết quả cũ thì giữ lại.

Nếu không tốt hơn, thử bước di chuyển thứ hai:

$$
FP'=\mu_2FP+\tau_1(SSP-FP)+\tau_2(SP-FP)
$$

Nếu lần thứ hai vẫn không tốt hơn thì giữ nguyên lời giải cũ.

Các hệ số ngẫu nhiên theo bài báo:

$$
\mu_1\sim U(\theta,\beta)
$$

$$
\mu_2\sim U(0,\theta)
$$

$$
\tau_1,\tau_2\sim U(0,2)
$$

Trong đó $U(a,b)$ là phân phối đều trên khoảng từ $a$ đến $b$.

**Ví dụ trực quan:** Một cầu thủ có vị trí `[0.2, 0.3]`, SP ở `[0.5, 0.6]`, SSP ở `[0.8, 0.7]`. Cầu thủ sẽ thử điều chỉnh vị trí dựa trên hướng của SP và SSP.

Mục tiêu: giúp các lời giải của đội thắng tiến gần đến những lời giải tốt.

### 6.2. Provocation Operator – Toán tử thúc đẩy

**Ý tưởng:** Cầu thủ dự bị yếu nhất của đội thắng muốn cải thiện thành cầu thủ chính.

Trước tiên, tính trung bình vị trí của các cầu thủ chính:

$$
C(i)=\frac{1}{nFixed}\sum_j FP(i,j)
$$

Sau đó, cầu thủ dự bị yếu nhất thử di chuyển theo hai công thức:

Lần thứ nhất:

$$
S'=C(i)+\chi_1(C(i)-S)
$$

Nếu tốt hơn thì chấp nhận.

Nếu không, thử lần thứ hai:

$$
S'=C(i)+\chi_2(S-C(i))
$$

Nếu cả hai lần đều không tốt hơn, thuật toán thay cầu thủ dự bị đó bằng một lời giải ngẫu nhiên mới.

Theo bài báo, hệ số được lấy ngẫu nhiên:

$$
\chi_1\sim U(0.9,1)
$$

$$
\chi_2\sim U(0.4,0.6)
$$

Mục tiêu: tạo cơ hội cho các lời giải dự bị tiến gần đến chất lượng của nhóm chính.

### 6.3. Mutation Operator – Toán tử đột biến

**Ý tưởng:** Đội thua cần thay đổi chiến thuật.

Thuật toán chọn một số cầu thủ chính của đội thua và thay đổi ngẫu nhiên lời giải của họ.

Trong ví dụ cơ bản ở bài báo, tác giả mô tả việc thay đổi 3 trong 11 cầu thủ chính.

Mutation giúp thuật toán khám phá những vùng khác trong không gian nghiệm, thay vì chỉ tập trung quanh các lời giải hiện tại.

### 6.4. Substitution Operator – Toán tử thay thế

**Ý tưởng:** Huấn luyện viên đội thua thử kết hợp hai cầu thủ dự bị để tìm ra những lời giải mới.

Chọn hai vector nghiệm $S_j$ và $S_k$, sau đó kết hợp:

$$
S_j^{new}=\alpha S_j+(1-\alpha)S_k
$$

$$
S_k^{new}=\alpha S_k+(1-\alpha)S_j
$$

Trong đó mỗi thành phần của vector $\alpha$ được lấy ngẫu nhiên từ đoạn [0,1].

Sau đó đánh giá các lời giải mới để xem chúng có tốt hơn không.

Mục tiêu: tạo ra những lời giải mới bằng cách kết hợp thông tin từ hai lời giải cũ.

## 7. Toàn bộ quy trình hoạt động của SLC

Có thể hình dung thuật toán qua sơ đồ sau:

```mermaid
flowchart TD
    A["Bắt đầu"] --> B["Nhập hệ phương trình và giới hạn biến"]
    B --> C["Chuyển thành hàm mục tiêu F(x)"]
    C --> D["Khởi tạo các cầu thủ và đội bóng"]
    D --> E["Đánh giá Player, SP, SSP và Team Power"]
    E --> F["Tổ chức các trận đấu"]
    F --> G["Xác định đội thắng và đội thua"]
    G --> H["Đội thắng: Imitation"]
    H --> I["Đội thắng: Provocation"]
    I --> J["Đội thua: Mutation"]
    J --> K["Đội thua: Substitution"]
    K --> L["Cập nhật lời giải tốt nhất SSP"]
    L --> M{"Đạt điều kiện dừng?"}
    M -- "Chưa" --> F
    M -- "Rồi" --> N["Xuất nghiệm và giá trị F(x)"]
    N --> O["Kết thúc"]
```

Các bước chính:

1. Nhập hệ phương trình cần giải và giới hạn của các biến.
2. Chuyển hệ phương trình thành hàm mục tiêu.
3. Sinh ngẫu nhiên các Player.
4. Phân chia Player thành các Team.
5. Đánh giá chất lượng các cầu thủ và đội bóng.
6. Tổ chức các trận đấu.
7. Đội thắng áp dụng Imitation và Provocation.
8. Đội thua áp dụng Mutation và Substitution.
9. Cập nhật SSP nếu tìm được lời giải tốt hơn.
10. Kiểm tra điều kiện dừng. Nếu chưa đạt, tiếp tục mùa giải.

## 8. Một mùa giải có bao nhiêu trận?

Nếu có $M$ đội bóng và mỗi cặp đội gặp nhau một lần, tổng số trận là:

$$
TotalMatch=\frac{M(M-1)}{2}
$$

Ví dụ với 3 đội:

- Đội 1 gặp đội 2.
- Đội 1 gặp đội 3.
- Đội 2 gặp đội 3.

Tổng cộng 3 trận trong một mùa giải.

**Lưu ý về bài báo:** Phần mô tả bóng đá nói mỗi cặp đội gặp nhau hai lần (sân nhà và sân khách), trong khi công thức (3) lại cho số trận tương ứng với mỗi cặp gặp một lần. Project này chọn cách mỗi cặp gặp nhau một lần trong mỗi mùa giải để nhất quán với công thức được hiển thị.

## 9. Cấu trúc source code

```text
Soccer-League-Competition/
│
├── algorithms/
│   ├── __init__.py
│   └── slc.py
│
├── problems/
│   ├── __init__.py
│   ├── base_problem.py
│   └── nonlinear_systems.py
│
├── models/
│   ├── __init__.py
│   ├── player.py
│   ├── team.py
│   └── league.py
│
├── utils/
│   ├── __init__.py
│   └── metrics.py
│
├── experiments/
│   ├── __init__.py
│   └── run_experiment.py
│
├── results/
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

### Chức năng từng file

| File | Chức năng |
|---|---|
| `algorithms/slc.py` | Cài đặt thuật toán SLC và 4 toán tử |
| `problems/base_problem.py` | Lớp mô tả hệ phương trình và hàm mục tiêu |
| `problems/nonlinear_systems.py` | Các bài toán thử nghiệm |
| `models/player.py` | Mô hình cầu thủ |
| `models/team.py` | Mô hình đội bóng |
| `models/league.py` | Mô hình giải đấu |
| `utils/metrics.py` | Tính thống kê kết quả |
| `experiments/run_experiment.py` | Chạy nhiều lần và xuất kết quả |
| `main.py` | Điểm bắt đầu chương trình |

## 10. Cài đặt môi trường

Yêu cầu Python 3.10 trở lên.

### Bước 1: Tạo môi trường ảo

Windows PowerShell:

```powershell
python -m venv .venv
```

### Bước 2: Kích hoạt

```powershell
.\.venv\Scripts\Activate.ps1
```

### Bước 3: Cài thư viện

```powershell
pip install -r requirements.txt
```

Các thư viện được sử dụng:

| Thư viện | Mục đích |
|---|---|
| NumPy | Tính toán vector và ma trận |
| SciPy | Hỗ trợ tính toán khoa học (có thể dùng trong mở rộng) |
| Matplotlib | Vẽ biểu đồ hội tụ |
| Pandas | Lưu và phân tích kết quả thực nghiệm |

## 11. Cách chạy chương trình

### Chạy hệ hai phương trình đơn giản

```powershell
python main.py --problem simple
```

### Chạy Case Study 2 trong bài báo

```powershell
python main.py --problem paper_case2 --seasons 1000
```

### Chạy Case Study 3 trong bài báo

```powershell
python main.py --problem paper_case3 --seasons 1000
```

### Chạy thực nghiệm nhiều lần

```powershell
python -m experiments.run_experiment --problem simple --runs 20 --seasons 300
```

Thay `simple` bằng `paper_case2` hoặc `paper_case3` để thử các hệ phương trình khác.

## 12. Đọc kết quả chương trình

Sau khi chạy, chương trình hiển thị:

- Vector nghiệm tốt nhất tìm được.
- Giá trị hàm mục tiêu $F(x)$.
- Vector residual (giá trị từng phương trình tại nghiệm tìm được).
- Số mùa giải đã chạy.
- Số lần gọi hàm mục tiêu.

Ví dụ, nếu kết quả:

```text
x1 = 0.707106...
x2 = 0.707106...

Objective F(x): 1.2e-15
```

thì hàm mục tiêu rất gần 0. Đây là dấu hiệu nghiệm gần đúng tốt.

### Kết quả thực nghiệm

Chạy `experiments.run_experiment`, thư mục `results/` sẽ có:

- CSV: kết quả từng lần chạy.
- TXT: thống kê best, worst, mean, standard deviation và median.
- PNG: biểu đồ hội tụ.

Vì SLC là thuật toán ngẫu nhiên, mỗi lần chạy có thể cho kết quả khác nhau. Vì vậy, nên chạy nhiều lần và báo cáo thống kê thay vì chỉ chọn một lần chạy tốt nhất.

## 13. Thông số thuật toán

Các thông số trong chương trình:

| Tham số | Ý nghĩa | Giá trị mặc định |
|---|---|---:|
| `n_teams` | Số đội bóng | 3 |
| `n_fixed` | Số cầu thủ chính mỗi đội | 11 |
| `n_substitutes` | Số cầu thủ dự bị mỗi đội | 11 |
| `n_seasons` | Số mùa giải tối đa | 200 |
| `beta` | Cận trên của khoảng lấy $\mu_1$ | 1.0 |
| `theta` | Ranh giới hai khoảng lấy $\mu_1,\mu_2$ | 0.7 |
| `chi1` | Hệ số provocation thứ nhất | 1.0 |
| `chi2` | Hệ số provocation thứ hai | 0.5 |
| `tolerance` | Ngưỡng dừng theo hàm mục tiêu | $10^{-10}$ |
| `seed` | Hạt giống sinh số ngẫu nhiên | 42 |

Bài báo khuyến nghị $\beta$ trong khoảng [1,2], $\theta$ trong [0,1], $\chi_1$ gần 1 và $\chi_2$ gần 0.5. Các giá trị mặc định trong project là một cấu hình cụ thể để bắt đầu thử nghiệm, không phải cấu hình duy nhất.

## 14. Những điểm cần biết về phiên bản triển khai

Đây là project học tập triển khai SLC dựa trên bài báo gốc, không phải tuyên bố tái tạo nguyên văn mọi chi tiết thí nghiệm của tác giả.

Một số quy tắc vận hành chưa được bài báo quy định đầy đủ. Project hiện chọn các quy tắc sau:

1. **Chia đội ban đầu:** sắp xếp các lời giải theo cost rồi phân phối luân phiên vào các đội.
2. **Mutation:** lấy mẫu lại toàn bộ vector của cầu thủ được chọn trong giới hạn biến; chỉ giữ nếu cost tốt hơn.
3. **Substitution:** chỉ chấp nhận cặp vector mới nếu cost trung bình của cặp giảm.
4. **Promotion/Relegation:** chưa triển khai trong phiên bản cơ bản.
5. **Trận đấu:** mỗi cặp đội gặp nhau một lần trong một mùa giải.
6. **Tránh chia cho 0:** dùng epsilon khi tính sức mạnh cầu thủ.

Ngoài ra, trong code hiện tại, `chi1` và `chi2` là các giá trị cố định do người dùng cấu hình, trong khi bài báo mô tả chúng được lấy ngẫu nhiên trong các khoảng tương ứng. Đây là một điểm khác biệt cần lưu ý khi đối chiếu kết quả với bài báo.

## 15. Tài liệu tham khảo

Moosavian, N., & Kasaee Roodsari, B. (2014). *Soccer League Competition Algorithm, a New Method for Solving Systems of Nonlinear Equations*. International Journal of Intelligence Science, 4, 7–16.

https://doi.org/10.4236/ijis.2014.41002

---

**Mục tiêu học tập:** Sau khi đọc README và xem source code, người học nên hiểu được:
1. Vì sao hệ phương trình được chuyển thành hàm tối ưu.
2. Vì sao một Player đại diện cho một vector nghiệm.
3. SP và SSP khác nhau như thế nào.
4. Team Power và xác suất thắng được tính ra sao.
5. Bốn toán tử Imitation, Provocation, Mutation, Substitution hoạt động như thế nào.
6. Vì sao cần chạy nhiều lần để đánh giá một thuật toán ngẫu nhiên.

---

## 16. Giao diện web trực quan (HTML/CSS/JavaScript)

Project có thêm giao diện web để quan sát kết quả SLC thay vì chỉ chạy trong terminal. Giao diện sử dụng **Flask** làm cầu nối giữa Python và trình duyệt; thuật toán tối ưu vẫn được thực thi bởi `algorithms/slc.py`.

### Chạy giao diện

Cài đặt các thư viện (nếu chưa cài):

```bash
pip install -r requirements.txt
```

Khởi động web server:

```bash
python -m web.app
```

Mở trình duyệt tại:

```text
http://127.0.0.1:5000
```

### Các chức năng

- Chọn một trong các bài toán mẫu: hệ 2 biến, Paper Case Study 2 hoặc Paper Case Study 3.
- Thiết lập số mùa giải, số đội bóng và random seed.
- Chạy thuật toán Python thật thông qua nút **Chạy thuật toán**.
- Theo dõi giá trị objective tốt nhất, số mùa giải, số lần đánh giá hàm và trạng thái hội tụ.
- Xem biểu đồ hội tụ theo mùa giải và phát lại tiến trình.
- Xem thông tin từng đội: Team Power, Star Player (SP), cầu thủ chính và cầu thủ dự bị.
- Xem nghiệm tốt nhất toàn giải (SSP) và vector sai số của hệ phương trình.

### Cấu trúc phần giao diện

```text
web/
├── app.py                 # Flask server và API gọi thuật toán SLC
├── templates/
│   └── index.html         # Cấu trúc trang web
└── static/
    ├── style.css          # Giao diện và responsive layout
    └── app.js             # Gọi API, vẽ biểu đồ và hiển thị dữ liệu
```

> Lưu ý: biểu đồ tiến trình được phát lại từ lịch sử nghiệm mà Python trả về sau khi chạy xong. Đây là hoạt ảnh trực quan hóa lịch sử, chưa phải chế độ cập nhật từng trận đấu theo thời gian thực. Thông tin đội bóng được hiển thị là trạng thái cuối cùng sau khi thuật toán hoàn tất.
