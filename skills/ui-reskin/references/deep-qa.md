# Kiểm tra UI từ bước 5 đến bước 8

Dùng cùng [kế hoạch QA](lean-ui.md), không mở thêm vòng duyệt. Giữ nguyên Gallery và nút Approve. Quyết định nghệ thuật thuộc Artist. Kết quả kỹ thuật không ghi vào UI_APPROVALS.json.

## Chọn độ sâu tự động

- ui_review.py plan tính riêng phạm vi full/delta và độ sâu standard/deep. Với thay đổi thường, kiểm trạng thái, ảnh, metrics, callback, layout, font, tương tác, responsive theo Technical QA. Một thay đổi toàn cục luôn làm mất hiệu lực cache liên quan.
- Khi có componentMaster hoặc layoutContractSha256, mỗi ca cần chụp dùng Deep. Không chụp lại các màn không liên quan khi có bằng chứng hợp lệ. Đặt risks thành danh sách lý do nếu phát hiện nguy cơ hình học hay sai lệch bất thường chưa có trong mapping. Khi đó kiểm đủ và yêu cầu dữ liệu Deep. Xóa cờ sau khi đã xử lý và đo lại.
- Dự án cần kiểm hình học phải gắn Master. Dự án chỉ cần kiểm quan hệ bố cục có thể gắn riêng layoutContractSha256 và designSize vào map. Thiếu adapter hoặc dữ liệu thì báo BLOCKED cho phép đo đó. Không bỏ pin hoặc xóa ràng buộc để vượt kiểm tra.
- Dùng Python 3.10+, Pillow >= 9.1 và jsonschema >= 4.18 cho Deep. Node 18+ cho runner JavaScript. Dùng adapter của game xuất số đo thật. Các ví dụ và fixture chỉ dùng kiểm công cụ.

## Bước 5 · Trích xuất chuẩn và binding

1. Xuất thông số chuẩn từ Design System sang Master theo [schema](../assets/templates/component-master.schema.json) và [ví dụ](../assets/templates/UI_COMPONENT_MASTER.example.json). Lưu ID, phiên bản x.y.z, reference là kích thước thiết kế của game theo chiều ngang và dọc. Công cụ đo theo Expand đồng đều. Không thay camera game để khớp ví dụ. Với transform khác cần quy đổi của engine và kiểm tương đương trước khi xác nhận. Dùng đơn vị thiết kế cho Master, pixel bitmap cho paint, thứ tự inset trái/trên/phải/dưới.
2. Đặt quan hệ layout từng family trong [layout.json](../assets/templates/UI_LAYOUT_CONTRACT.example.json). Dùng đúng vai trò thực, phân biệt panel, popup, nội dung, item, HUD, nút. Đặt giới hạn trên và dưới cho padding, margin và khoảng cách. Dùng family khác cho state thưa. Khai báo mọi state, ghi notApplicable với lý do cụ thể khi không áp dụng. Gắn SHA-256 byte gốc của layout vào layoutContractSha256 của Master. Thay chuẩn chung bằng phiên bản mới, giữ bản cũ trong checkpoint. Không nhân đôi cùng giá trị ở map và Master.
3. Xuất scene từ prefab, controller hoặc adapter đã resolve biến thể. scene.json có game, revision, components là bảng giá trị thực cùng cấu trúc components của Master và states như ví dụ. Không dùng dữ liệu kỳ vọng hoặc yêu cầu chỉnh sửa làm số đo thực.

~~~json
{"game":"puzzle","revision":"r1","components":{},"states":{"play":{"boost1":{"component":"booster","state":"enabled"}}}}
~~~

Điền components từ game thật trước khi chạy. Giữ riêng index.json từ router để so phạm vi. Dùng snapshot_inputs.py theo lean-ui.md cho dependency và hash. Bỏ master và instances nội tuyến trong map khi chuyển sang Master chi tiết. Chạy từ thư mục scripts với đường dẫn phù hợp.

~~~sh
python bind_ui.py --map mapped1.json --scene scene.json --master component-master.json --layout layout.json --out before
~~~

Lần sau thêm --previous before/map.json và dùng thư mục mới. Bỏ --layout khi thực sự không có quan hệ layout áp dụng và không có pin. Lệnh tạo map.json cùng snapshot.json chứa giá trị ghi đè của game. Chữ ký từng state được tính từ các component thực sự hiển thị. Dùng map đầu ra này cho plan và verify.

## Bước 6 · Chỉ sửa thuộc tính được yêu cầu

- Từ yêu cầu gốc, ghi allow gồm đúng các đường dẫn thuộc tính và giá trị from/to vào [request.json](../assets/templates/review.example.json) trước khi sửa. Khóa masterSha256 và baselineSha256 từ checkpoint tin cậy, giữ ngoài vùng build. Đổi màu không cho phép đổi viền. Sửa riêng một nút dùng ID biến thể riêng. Đổi hình học hoặc chữ cần geometryVariant gồm id, revision, source trỏ cùng yêu cầu. Không thêm bước xin duyệt mẫu.
- Tạo snapshot sau sửa bằng bind_ui.py từ nguồn thực. So bản trước và sau cùng Master. Khi thay chính chuẩn chung, kiểm diff các giá trị hiệu lực với yêu cầu trên phiên bản cũ trước khi phát hành chuẩn mới. Tăng version, gắn lại pin rồi kiểm đủ bằng milestone. Không so hai phiên bản qua cùng mã hash.
- Không đưa code giao dịch, gameplay hoặc nội dung save vào bản đổi UI. Kiểm source diff và thao tác độc lập. Công cụ xác minh các trường đã khai báo và quan sát được, không thể tự xác thực tác giả của yêu cầu.

## Bước 7 · Dùng lại một lần chụp

Dùng [cấu hình mẫu](../assets/templates/review.example.json). Tách khóa gate thành gate.json, change thành request.json. Khóa game minh họa snapshot do bind_ui sinh. Tất cả đường dẫn trong cấu hình phải nằm trong thư mục chứa file đó. Lần đầu chỉ dùng master, after, next và layoutContract nếu có. Lần sửa dùng cả prior, before, request. Khi chỉ kiểm layout, dùng layoutContract và next. next.ledger trỏ đúng đường dẫn mới của --out. Không tạo ledger bằng tay.

~~~sh
python ui_review.py plan --map after/map.json --index after/index.json --evidence-root evidence --previous before/ledger.json --event edit --run r2 --out plan2.json
node capture-plan.cjs plan2.json after/map.json after/index.json evidence adapter.cjs fresh2.json
python ui_review.py verify --map after/map.json --index after/index.json --evidence-root evidence --previous before/ledger.json --event edit --run r2 --receipts fresh2.json --gate gate.json --out after/ledger.json
~~~

Dùng chung một evidenceRoot qua các lần sửa để mở lại ảnh cũ. Lần đầu đổi event sang baseline và bỏ --previous. Với ca Deep, adapter có thể trả {components, layout} từ session.measure({shot, directory, root, id}) rồi khôi phục state ban đầu. Khi đó bỏ trường measurements. Hoặc dùng paint.json riêng có format=1, game, revision, cases và layout theo khóa state@view. Các đường dẫn ảnh/mask trong chứng cứ tính từ evidenceRoot.

- cases[key][instance] chứa component, semanticState, locale, shot, rect, cameraScaleXY, pivot, anchor, renderMode, radius, stroke, bevel, gap, padding, insets, inkInsets, safeMargin, opticalLabelOffset, hitbox, slots, art và dữ liệu text khi có nhãn. masks.face, masks.stroke, masks.bevel là các PNG alpha riêng kèm file và sha256. Không dựng lại mask từ thông số khai báo. Đo progress ở 0/1/50/99/100%, kiểm clip cả fill và sọc. Xem tests/fixtures/ui-master/capture.cjs và game.html.
- layout[key] chứa game, revision, shot, route, state, nodes và actions. Đo inner/ink thật sau khi tải font và ổn định animation. Ghi pointer, hit, clip, callback, route, thứ tự resize/scroll và ảnh trước/sau bằng đầu vào thật. Xem tests/fixtures/layout-master/capture.cjs.
- verify tự gọi quality_gate.py trong cùng lần xác minh. So outline, alpha, vùng co giãn, vị trí slot, glyph, vùng chạm và pixel của các component cần bảo vệ. inspectInGallery đánh dấu phần đổi hình cần Artist xem tại Gallery hiện có. Dùng review_sheet.py LEDGER EVIDENCE OUT.png để xem nhanh các ca mới và bất thường. Không đưa toàn bộ ảnh vào prompt.

## Bước 8 · Điều kiện dùng lại

Chỉ dùng ledger hoàn tất. guard=VERIFIED gắn kết quả Deep với bản ghi và guard=STANDARD dành cho các kiểm chuẩn. PENDING là trạng thái trung gian. BLOCKED phải xử lý nguyên nhân. Khi không thay đổi, release-check có thể dùng lại toàn bộ bản kiểm đủ cùng revision. Nếu phải chụp mới, cung cấp --gate tương ứng. Luôn kiểm riêng gói xuất và trạng thái Approve của Artist. Không đưa script QA, fixture, adapter hay Gallery vào game phát hành.

## V3 · Auto Layout sau bước 4

Tích hợp trong bước 5–8. Không đổi concept, vị trí chủ đạo, cơ chế hay Gallery. Chỉ gắn nhóm được phép thay đổi. Lấy từ source và reference gốc thứ tự, anchor, vùng gameplay, padding, font, vùng chạm, min/max, quy tắc ẩn và vị trí cố định. Giữ thành phần đã khóa. Dùng token hiện có và xuất cùng một cây cho runtime và QA. Không chạy hai bộ tính vị trí trên cùng container.

### 5. Chọn quy tắc

Dùng [layout.js](../assets/layout.js) dạng script GameKitLayout hoặc require() trong Node. Cây khai báo từ cha đến con, ID duy nhất, kích thước và khoảng cách theo đơn vị thiết kế. [Schema](../assets/templates/component-master.schema.json) có $defs/autoLayout. Dùng ID component để liên kết geo của Component Master. Một Master V2 vẫn dùng được. Với policy theo từng trục, khai báo sizePolicy.width và height bằng object có mode, min/max tùy chọn và value cho fixed/percent. Đặt cùng giá trị tham chiếu khi Master đã có chiều rộng/cao cố định. Không truyền padding hai lần.

```js
const tree = {
  id:'hud', mode:'column', padding:'edge', gap:'small',
  children:[
    {id:'top', mode:'row', width:'fill', height:56, justify:'space-between',
     align:'center', children:[{id:'coin',width:110,height:44},{id:'gear',width:44,height:44,interactive:true}]},
    {id:'space',height:'fill',width:'fill'},
    {id:'tools',width:'fill',height:64,justify:'space-evenly',align:'center',gap:8,maxGap:24,
     collection:{key:'boosters',minCount:0,maxCount:5,template:{width:48,height:48,interactive:true}}}
  ]
};
const bindings={tokens:{edge:16,small:12}, data:{boosters:[{id:'a'},{id:'b'}]}};
const plan=GameKitLayout.create().layout(tree,{width:360,height:640,scale:1,safe:[0,20,0,12]},bindings);
```

- mode row, column, row-reverse, column-reverse hoặc grid. justify start, end, center, space-between, space-around hoặc space-evenly. align, alignSelf dùng start/end/center/stretch/baseline. Baseline dùng cho hàng. Dùng alignContent để phân phối các dòng. wrap nhận true, false, wrap, nowrap và wrap-reverse. gap là khoảng cách cơ sở. Có thể dùng rowGap, columnGap, minGap, maxGap. Khi phân phối vượt trần, căn giữa nhóm. Không co khoảng cách dưới giới hạn đã đặt.
- width/height có thể là số, hug, fill hoặc {mode:'percent',value:0.9,min:120,max:400}. aspect là rộng/cao, đặt một trục để suy ra trục còn lại. grow và shrink là trọng số. Mặc định cố định không co, fill nhận phần dư. margin và padding theo trái, trên, phải, dưới. Mỗi token là khóa tham chiếu một số trong bindings.tokens. Không đổi dữ liệu, không đảo callback theo thứ tự vẽ.
- Grid dùng columns dạng số hoặc auto, minCell, maxCell, cellAspect. Dùng width:'fill' cho card. Chỉ định slot từ 0 để giữ ô trống. Với collection, cung cấp mảng data có id, slot hoặc hidden khi cần. Dùng textKey cho trường dữ liệu nhãn và template cho cây item. Không trộn danh sách tĩnh và collection trong cùng node. Các item dùng ID nhóm.id, phần con dùng nhóm.id.idCon. Khai báo state hoặc fixture riêng cho từng số lượng và kiểm ID thực với router. Không biến đổi inventory giữa hai revision của cùng ca kiểm tra style.
- position flow, absolute hoặc overlay. Dùng target là ID anh em đã xếp trước, anchor và pivot dạng [0..1,0..1], hoặc anchor top-right, bottom-left, center… offset di chuyển cả ô, optical chỉ bù hình bên trong. Giữ overlay ngoài luồng. Khai báo interactive và hitOutsets đúng source. Chỉ miễn kiểm chồng vùng bấm khi chủ đích được xác nhận bằng allowHitOverlap chứa các ID liên quan.
- breakpoints là mảng {minWidth,maxWidth,set} theo chiều rộng thiết kế. view.width, height, safe, protected (danh sách rect), scroll (theo ID), tọa độ kết quả và hit đều cùng hệ pixel của đích. scale là số pixel đích trên một đơn vị thiết kế. Dùng scale=1 cho CSS pixel nếu thiết kế tương ứng. Với Canvas đặt scale theo camera, tính cả DPR đúng một lần. Ràng buộc protected áp dụng cho interactive hoặc protect. Chỉ truyền vùng cấm theo state gameplay thực.
- Với chữ, đo sau khi font tải, truyền fontSize, weight, font và lineHeight. Ưu tiên hug trong giới hạn, sau đó dùng minGap và grow/shrink đã phê duyệt. Chỉ bật wrap, wrapText, compact (số), minFont, maxLines hoặc ellipsis (bắt buộc secondary) khi được phép. Khi thiếu chiều cao, dùng overflow:'scroll-y' hoặc 'scroll-body' trên chính body có kích thước giới hạn, giữ header/footer ở ngoài. Không cắt giá, phần thưởng hay CTA. Nếu vẫn tràn, plan.errors là lỗi phải xử lý, không bàn giao.

### 6. Đo và vẽ

- DOM dùng host position:relative có kích thước xác định, không border, cung cấp node thật cho từng ID. Gọi const adapter=GameKitLayout.dom(host, id=>nodes.get(id)); adapter.render(tree,view,bindings). Dùng lớp layout riêng không có margin, transform hay border ngoài kiểm soát. CSS Flex/Grid xếp các con, còn container baseline, bounded wrap phức tạp hoặc managed:true chỉ dùng tọa độ engine. Dùng lớp con riêng cho icon và nhãn dạng text thuần. Không gắn adapter vào node chứa HTML phong phú. ResizeObserver và sự kiện font cập nhật lại. Khi thay đổi dữ liệu, locale, token, hidden hoặc danh sách, cập nhật node thật và gọi render. Dùng options.view để đọc safe area/scale mới, adapter.measure() lấy rect thật và destroy() khi đóng.
- Canvas và no-DOM dùng const adapter=GameKitLayout.canvasAdapter(ctx,paint). Gọi adapter.update(tree,view,bindings) khi đầu vào thay đổi. Callback paint(ctx,node,entry,scale) vẽ vào entry.paint. Có thể dùng drawLabel, roundedPath hoặc GKS9.draw9 từ runtime sprite. Khi game xóa canvas cần vẽ lại, truyền true ở đối số thứ tư. Adapter không xóa nền game. Dùng adapter.hit(x,y) sau khi đổi pointer sang pixel backing store. Truyền scroll từ engine, không tự ghi save hoặc thay đổi callback. Khi font tải xong gọi invalidate rồi update. Đối với native engine khác, dùng hệ thống layout có sẵn và xuất geometry theo cùng contract.
- Giữ một engine cho từng cây. measure từ lá lên, bố trí từ cha xuống, đo lại khi giới hạn dòng thay đổi. Cây lặp ID, phụ thuộc overlay không tồn tại hoặc lồng quá sâu bị chặn. Khi cấu hình không đổi trả cùng kết quả, cache theo cây con và ràng buộc. Dùng changed để chỉ cập nhật phạm vi cần thiết. Không dựng lại engine mỗi frame.

### Button và frame 9-slice

Ưu tiên token được duyệt, sau đó số đo mẫu thật. Không có quy định chung bắt buộc cho tỷ lệ chữ/nút. Hàm estimate gợi ý theo chiều cao mặt nút trống. Hàm button dùng font metrics của nội dung thực. Không cộng hai bộ padding. Chốt token theo family một lần. Ví dụ L.button({id:'play',label:'PLAY',font:'Arial',fontSize:16,weight:700,face:[0,0,0,8],style:{lineRatio:1.25,verticalRatio:0.5,sideRatio:1}},L.canvasMeasure(ctx)). Với chữ 16 và 32, dòng 20 và 40 cho mặt nút cao 40 và 80 nếu phần mực không vượt dòng. Đáy 8 làm tổng chiều cao thành 48 và 88. Đổi cỡ chữ trong nút cố định phải đo lại, không tự nhân kích thước cả nút.

- Tách face (phần viền/đế loại khỏi mặt), padding nội dung, stroke, hitOutsets và slice (góc không co). Nếu padding Master đã bao gồm đế, trừ phần face trước khi gán padding. Kéo rộng 9-slice không đổi token. Dùng opticalHint từ alpha để gợi ý dịch hình, xác nhận bằng mắt. Giữ ô tương tác cố định. Dùng visualPadding với inkInsets để bù khoảng rỗng của artwork. Không suy ra kích thước vùng bấm từ độ rộng hình vẽ.
- Đặt radius theo style ở panel trong, outerFrom trên khung ngoài trỏ tới ID panel đó. Quy tắc áp dụng cho hai biên đồng tâm. Mỗi góc cộng phần cách biên thực vào bán kính trong. Ví dụ 16 + 8 = 24, khi tăng khoảng cách thành 12 thì thành 28. Nếu hai cạnh cách khác nhau thì dùng bán kính elip theo hai trục. Thay riêng stroke không thay padding. Sprite đã khóa khác kết quả thì báo lỗi, tạo biến thể theo yêu cầu Artist. Không tự vẽ lại PNG hoặc kéo méo góc.

### 7–8. QA và bàn giao

- Gắn autoLayout={spec:tree,tokens:...,data:...} vào đúng state của map. Dùng cùng cấu hình với runtime. Bổ sung reference khi cần, protected và scroll theo pixel đo. Khi cần đo text trong replay, cung cấp metrics[id][size][chuỗi] gồm width, baseline từ renderer cho từng phép đo (kể cả Mg). Không gửi mã game cho bộ replay. Đổi tree, token hoặc dữ liệu liên quan sẽ làm mới fingerprint của state. Đổi font toàn cục và chuẩn chung vẫn kiểm đủ.
- Khi không gắn Master, session.measure nhận shot, trả auto:{shot,rects} trong details với rect [x,y,w,h] đo độc lập từ render thật của mọi node theo pixel ảnh, gồm ID động. Khi dùng Master, cung cấp paint theo Deep QA và ánh xạ ID từng instance sang component tương ứng của tree. Kiểm thay đổi chỉ cho phép dịch chuyển khi hai lần chạy lại cùng quy tắc khớp hai kết quả render. Nếu đổi chính layout, cần kiểm đủ bộ chuẩn mới và trạng thái duyệt cũ theo phạm vi. Không miễn kiểm hình học, pixel hay vùng chạm của V2.
- Với contract nhóm khoảng cách động, dùng quan hệ distributed, parent, items theo thứ tự hiển thị của một dòng, axis x/y, mode space-between/space-around/space-evenly, padding [đầu,cuối], gap cơ sở, min/max. Giữ gap chính xác cho khoảng cách cố định. Chụp trên đúng game, đối chiếu safe area, padding, hit, overlay, overflow, ngôn ngữ và CTA. Kết quả tính toán không thay cho ảnh thật. Giữ nguyên Gallery, Approve và luồng xuất của V2.


## V4 · Nút và tab sau bước 4

Thực hiện trong Layout Contract hiện có. Không chạy song song helper V3 và cấu hình controls trên cùng một nút. Không thay đổi bước 1–4, cách tạo artwork, style icon, frame, Gallery, Approve hoặc hành vi game. Bản V3 không gắn controls vẫn dùng API cũ.

### Quyết định của Artist

Áp dụng từng thuộc tính hình học theo thứ tự Artist → Design System và Component Master → trường reference được yêu cầu → mặc định. Nếu Artist yêu cầu rõ thay tỷ lệ theo ảnh, lưu giá trị đo được vào artist đúng phạm vi. Không tự dùng hình tham khảo mới để ghi đè. Chỉ truyền số đo bố cục, không truyền font family, hình ảnh hoặc style qua các lớp này. Không sửa master nếu chỉ yêu cầu một instance. Đặt khóa trong bindings.layout.artist, design, reference và useReference theo thứ tự phạm vi * → role → component → popup → group → id. Trong một lớp, phạm vi cụ thể hơn thắng. Cấu hình node trực tiếp là layout hiện hành. Số đo của asset, nhận xét AI, vai trò và cách ngắt câu cần Artist kiểm tra. Code tính hình học và từ chối bố cục bất khả thi.

### Tích hợp trong source

Ví dụ dưới đây dùng trực tiếp assets/layout.js. Các số đo theo đơn vị thiết kế. Tạo đúng font và cân nặng như renderer của game.

~~~js
const L = GameKitLayout;
const spec = {
  id: 'footer', controls: {
    buttonHeight: 80, face: [0,5,0,9], font:'Arial', weight:900,
    arrangement:'row', allowStack:true, fontGroup:'level-actions',
    items:[
      {id:'play',label:'Play',icon:{asset:'play'}},
      {id:'video',label:'Xem video',icon:{asset:'reward'}}
    ]
  }
};
const bindings = {layout:{
  design:{footer:{gap:16}},
  artist:{video:{iconSize:32}},
  reference:{footer:{gap:12}}, useReference:{footer:['gap']}
}};
const metrics=Object.create(null);
const engine=L.create(L.recordMetrics(L.canvasMeasure(ctx),metrics));
const plan=engine.layout(spec,{width:432,height:300},bindings);
if(plan.errors.length) throw Error(plan.errors.join(', '));
const hit=L.canvas(ctx,plan,(context,node,entry,scale)=>{
  if(node.controlText) L.drawLabel(context,node,entry,scale);
  else drawExistingArtwork(context,node,entry,scale);
});
~~~

- Trên DOM, dùng L.dom(host,resolve,{metrics}) rồi render(spec,view,bindings). resolve(id,node,parent) trả phần tử hiện có hoặc tạo đúng node còn thiếu khi mở rộng. Khi chỉ nhận id, trả phần tử đã tạo. Không thay node tương tác gốc và callback. Dùng button thật khi cần điều hướng bàn phím. Các node sinh ra là lớp bố trí chuyên dụng. Ẩn node không dùng, gọi destroy khi tháo màn hình. Xem tools/smoke_controls.cjs để thử renderer thật. Giữ tỷ lệ font và outline của game, chuyển đổi kích thước về pixel ảnh trước khi replay. Canvas cần invalidate sau khi font tải xong, DOM đã lắng nghe loadingdone.
- Trong một lần layout dùng role hoặc fontGroup chung cho các nút cùng chức năng kể cả ở nhiều card. Mặc định các nút trong một nhóm dùng chung fontSize và chiều cao ngoài. Không gộp theo số dòng. Khi một nhãn xuống dòng, nút một dòng dùng cùng cỡ. Không thay kích thước icon. Với nhiều màn hình tách tree, khóa cỡ chung trong Design System theo danh sách nhãn và locale đã kiểm. Nếu khác chiều cao trong một role thì sửa khai báo hoặc báo cho Artist.
- Chiều rộng controls lấy từ width của node hoặc vùng khả dụng. Khi nằm giữa các cột đã chia, cấp rõ chiều rộng slot từ container hoặc breakpoint. Đặt nút cuối popup bằng vị trí flow hoặc position absolute và anchor bottom theo V3. popupFooter:true thêm lề hai bên và đáy 0,3H. Dùng sideInset và bottomInset riêng nếu khung đã có padding. Chỉ cấp expandTo trong phạm vi cha được phép. Mỗi lần thay đổi kích thước phải tính lại cây và kiểm hitbox.
- BTN01–06. type icon, compact, double, doubleWide, primary, wide, fill cho tỷ lệ 1, 1.8, 2.2, 2.5, 2.6, 3, đầy khung. slot dùng kích thước bố cục. Mặc định 2.6 cho hàng đơn và 2.2 cho hàng đôi. Dùng ratio, minWidth, maxWidth để điều chỉnh. Wide là lựa chọn thiết kế. Text dài chỉ giãn khi vượt safe zone. capRatio .32 đo theo H hoa, icon mặc định .4H, iconGap .1H, outline .02H. icon.side end đặt icon sau chữ. sidePadding .4H, compactPadding .25H cho hàng đôi khi cho phép, safeY .1H tính trên mặt sau khi trừ face. Với H 80 và face như ví dụ thì còn 50 px cho khối chữ gồm cả dấu và outline. Đặt hitOutsets, optical và slice độc lập. Dùng renderer 9-slice hiện có khi asset thích hợp.
- lines nhận single, auto, two hoặc explicit với ký tự xuống dòng. breaks là danh sách vị trí cắt hợp lệ theo chỉ số chuỗi JS, dùng khi cần kiểm soát ngắt theo ngôn ngữ. Hệ thống cân bằng hai dòng tại khoảng trắng hoặc ranh giới chữ CJK được hỗ trợ. Không cắt số tiền hay thêm dấu ba chấm. Nhóm một dòng ưu tiên 100%, hai dòng dùng multilineScale .78 rồi thử giảm dần từng điểm phần trăm tới ceil(.78 × .90 × 100) = 71%. minScale mặc định .9 và minFont là sàn tuyệt đối. Không giảm dưới sàn để ép vừa.
- BTN07–09. arrangement single, row, column, 2+1, 1+2 hoặc mảng số phần tử mỗi hàng. Giữ thứ tự ID, gap và chiều cao. Hàng đôi chia đều trước. Hàng đơn độc lập. distribution hỗ trợ independent, widest, equal, fill, custom với fixedWidth từng item. Cho phép ngắt dòng trước khi thử lệch chiều rộng, mở rộng vùng được phép hoặc xếp dọc bằng allowRedistribution, expandTo, allowStack. Không tự sửa popup, chuyển hướng hành động hoặc nới quyền. Khi không vừa, giữ lỗi no safe fit và báo nhóm cần xử lý.
- A01–A04, A06–A09. price là chuỗi giá chính xác, icon đi cùng số và priceGap là gap bên trong cụm. widthGroup đồng bộ cột giá giữa card. pin neo cạnh, badge neo góc dùng asset, anchor, size, offset. Không đặt badge lên nội dung. subtitle và subtitleSize cho cấp thông tin phụ. progress gồm value từ 0 đến 1, text, width, height và fontSize. Thay đổi theo items hoặc dataKey đọc từ bindings.data. State locked, disabled và completed khóa vùng bấm mặc định. Dùng cùng slot có width cố định cho nhiều trạng thái. Chuyển dữ liệu theo logic game, không suy luận mua hàng hay trao thưởng từ màu sắc. Ẩn bằng hidden khi được phép reflow.
- A05 và TAB01–08. Đặt controls.tab thành segmented, attached hoặc separated. selected là ID được chọn. Dùng một group cho từng cấp. Giữ nguyên nhóm còn lại nếu source không reset. Tab kế thừa chiều rộng container, không dùng sàn CTA. distribution equal, content, weighted với weightShare, fixed với fixedWidth. Dùng group gap, tabPadding, capRatio, allowWrap, overflow scroll hoặc pageSize và page do game quyết định. Thử thu chữ chung trước khi cho tab xuống dòng. Không suy ra style từ reference. Nút liên kết panel dùng panelOverlap, activeOffset chỉ bù artwork qua biến CSS --gk-art-x/y hoặc node.artOffset trên Canvas. edge là first, middle, last hoặc single. Khi chuyển tab không thay role, font, weight, kích thước và vị trí ô. Trạng thái selected/pressed do renderer thể hiện theo master. Giữ nhãn ở mọi trạng thái để đo cùng một cỡ. Không xóa tab disabled khỏi layout.
- BTN10–12. Trong autoLayout của state đặt spec, layout, metrics, data, tokens, locale, fontRevision tương ứng. Cần đo mọi chuỗi đã thử kể cả H, Mg. Khi lưu evidence, details.auto chứa shot, rects, fontSizes theo đúng ID và pixel ảnh. Trên DOM thu từ adapter.measure() và adapter.fontSizes() rồi nhân tỉ lệ bitmap/CSS. Canvas lấy từ thông số thực tế đã vẽ. Replay từ chối sai hình học, font lệch từ 0.05 px hoặc thiếu dữ liệu. Kiểm ảnh, vùng bấm, ca đổi ngôn ngữ và font thật. Bất kỳ thay đổi layout ngoài phạm vi phải quay lại quy trình duyệt sẵn có. Chạy tests/controls.cjs, tests/test_controls.py và tools/smoke_controls.cjs cùng bộ V3 trước bàn giao.

Giới hạn mỗi nhóm tab hiển thị là 8, đặt maxTabs bằng 7 khi cần. Nếu danh sách vượt mức thì báo lỗi, trừ khi game đã cấp pageSize hợp lệ và quản lý chuyển trang. Không tự bỏ dữ liệu. Chạy thêm tools/smoke_control_overflow.cjs để kiểm mẫu từ 1 đến 8 tab.

### V4.1 · Kiểm tra chung trong bước triển khai và QA

Dùng một cây Auto Layout, cùng dữ liệu khi đo và khi vẽ. Các tên dưới đây là tham số của layout.js hiện có. Đọc đề nghị của Artist theo từng thuộc tính hình học, sau đó dùng Design System và Component Master. Reference chỉ cung cấp trường Artist yêu cầu qua useReference nếu chưa có giá trị cao hơn. Cuối cùng mới dùng mặc định. Không dùng thứ tự này để chọn asset, font, màu hoặc art style. Khi Artist đổi ratio của một nút, sàn đó thay cho chiều rộng cố định kế thừa. Đặt width của Artist nếu phải khóa cứng. minFont là giới hạn cứng. Nếu không vừa, báo chi tiết, không sửa Master.

- Truyền face theo trái, trên, phải, dưới, đã gồm viền và đáy. Không cộng lại slice hoặc bóng. Mặt 66 trên nút 80 giữ nguyên chuẩn đã duyệt. Khi mặt dày hơn, đơn vị tính mặc định là min(H, chiều cao mặt / faceRatio), với faceRatio mặc định 0.825. Tỷ lệ chiều rộng tối thiểu và hitbox vẫn theo khung ngoài. fontSize, iconSize, safeY, iconGap, sidePadding khai báo riêng được ưu tiên. Hai dòng vẫn theo quy tắc chung. Đặt pin.inset theo mép phải ngoài, pin mặc định cân tâm mặt. Badge và pin không được che nhau, nội dung hoặc ô bên cạnh.
- Collection mở template trước khi đo nhóm. Truyền labelKey, priceKey, stateKey, selectedKey, hiddenKey, subtitleKey hoặc progressKey trên item. Dùng ID ổn định và duy nhất trong mỗi template. Nút con có ID dạng danhSách.idDữLiệu.idNút và dataId của bản ghi. Ô lồng dùng đúng chiều rộng V3 cấp. Khi có nhiều nhóm cùng vai trò khác cây, gọi engine.layoutBatch([{spec,view,bindings}, ...]) trong cùng chu kỳ trước khi vẽ. Truyền controlLimits trả về vào bindings của từng màn hình và autoLayout khi replay. Đặt role hoặc fontGroup rõ ràng, widthGroup khi chung cột giá. Đo lại batch sau đổi dữ liệu, locale, fontRevision hay kích thước. Các lời gọi layout rời không dùng bộ nhớ toàn cục.
- Mặc định ba hành động thành 2+1. popupFooter neo đáy trong cha có chiều cao xác định, tránh vùng nội dung cha. Cho phép mở rộng nhóm bằng expandTo và mở rộng cha trực tiếp bằng popupExpandTo, trong giới hạn vùng an toàn, sau khi thử phân bổ lại nếu cho phép. Chỉ đổi hàng khi allowStack. distribution independent yêu cầu từng nút ôm nội dung trong cùng hàng. Không khai báo thì cặp nút vẫn chia đều. type slot giữ chiều rộng slotWidth hoặc width đã khóa, mặc định 2.6H. State completed thay nhãn bằng icon completedAsset hoặc khóa asset completed. Renderer phải ánh xạ asset đã được duyệt của game.
- Tab chọn bằng GameKitLayout.selectTab(spec, groupId, itemId, bindings), nhận cây mới rồi render. Chặn mục ẩn, khóa và disabled. parentGroup kèm onParentChange bằng reset để trở về initial hoặc tab khả dụng đầu tiên. Mặc định giữ lựa chọn. Các trang dùng chung cỡ chữ. Cho thu tabPadding tới minTabPadding trước khi hạ font, hoặc đặt allowCompact false. panelTarget trỏ tới ID panel cùng cấp đặt trước thanh attached. Chừa chỗ phía trên panel. DOM có options.art(el,node,artRect), Canvas đọc artRect, chỉ dời artwork. Dùng options.hit cho vùng bấm mở rộng nếu renderer DOM cần. Game giữ callback và giao dịch.
- QA sâu dùng verifyGlyphs trên DOM hoặc Canvas adapter, đối chiếu thêm ảnh thật vì bitmap giống ô trống chỉ là dấu hiệu. Đặt verifyControlText trong autoLayout và ghi details.auto.controlTexts từ adapter.controlTexts() hoặc chữ đã vẽ trên Canvas. Guard kiểm chuỗi gồm cả khoảng trắng. Hủy adapter bằng destroy() khi rời màn. Canvas có beforeRepaint và onLayout khi font tải xong. Ngoài bộ cũ chạy node tests/controls_integration.cjs và node tools/smoke_controls_integration.cjs với đường dẫn Chrome. Kiểm cả dữ liệu động, giá, dấu, font tải muộn, viền sprite, thứ tự bấm và các ca bị từ chối.
