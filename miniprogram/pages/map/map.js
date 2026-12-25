const app = getApp();
Page({
  data: {
    taskId: null,
    latitude: 30.5,
    longitude: 104.0,
    markers: [],
    polyline: [],
    isTaker: false,     // 根据登录用户判断
    intervalId: null
  },
  onLoad(options) {
    const taskId = options.taskId;
    this.setData({ taskId });
    this.fetchLocations();
    // 每5秒轮询位置
    const intervalId = setInterval(() => this.fetchLocations(), 5000);
    this.setData({ intervalId });
    // 同时上报自己的位置（需授权）
    this.startReportLocation();
  },
  onUnload() {
    if (this.data.intervalId) clearInterval(this.data.intervalId);
  },
  fetchLocations() {
    wx.request({
      url: `${app.globalData.apiBase}/location/${this.data.taskId}`,
      success: (res) => {
        if (res.data.code === 0) {
          const { publisher, taker } = res.data.data;
          let markers = [];
          let polyline = [];
          if (publisher.lat && publisher.lng) {
            markers.push({
              id: 1, latitude: publisher.lat, longitude: publisher.lng,
              iconPath: 'images/2.png', width: 30, height: 30
            });
          }
          if (taker.lat && taker.lng) {
            markers.push({
              id: 2, latitude: taker.lat, longitude: taker.lng,
              iconPath: 'images/1.png', width: 30, height: 30
            });
          }
          if (markers.length === 2) {
            polyline = [{
              points: [
                { latitude: publisher.lat, longitude: publisher.lng },
                { latitude: taker.lat, longitude: taker.lng }
              ],
              color: '#2B7CFF', width: 4, dottedLine: true
            }];
          }
          this.setData({ markers, polyline });
        }
      }
    });
  },
  startReportLocation() {
    const that = this;
    // 直接申请授权
    wx.authorize({
      scope: 'scope.userLocation',
      success: () => {
        wx.startLocationUpdate({
          success: () => {
            wx.onLocationChange((res) => {
              const { latitude, longitude } = res;
              that.setData({ latitude, longitude });
              wx.request({
                url: `${app.globalData.apiBase}/location/update`,
                method: 'POST',
                data: {
                  user_id: app.globalData.userId,
                  task_id: that.data.taskId,
                  lat: latitude,
                  lng: longitude
                }
              });
            });
          },
          fail: () => {
            wx.showToast({ title: '请授权位置信息', icon: 'none' });
          }
        });
      },
      fail: () => {
        wx.showModal({
          title: '需要位置权限',
          content: '请手动清除开发者工具授权数据，重新编译后允许定位',
          showCancel: false
        });
      }
    });
  }
})
