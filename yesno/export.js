// A fresh document is used per request. Only the original DSL sees user input.
async ({source, format, options}) => {
  const ui = startYesNo(assets, false)
  for (const [name, value] of Object.entries(options)) {
    document.getElementById(name).value = String(value)
  }
  ui.setCode(source)
  if (!ui.ready) return {error: document.getElementById('msg').textContent}
  return new Promise((resolve, reject) => {
    window.alert = message => resolve({error: String(message)})
    ui.setSave(blob => {
      const reader = new FileReader()
      reader.onload = () => resolve({data: reader.result.split(',')[1]})
      reader.onerror = () => reject(reader.error)
      reader.readAsDataURL(blob)
    })
    const button = format === 'apng' ? ui.apngButton : document.getElementById(format)
    Promise.resolve(button.onclick()).catch(reject)
  })
}
